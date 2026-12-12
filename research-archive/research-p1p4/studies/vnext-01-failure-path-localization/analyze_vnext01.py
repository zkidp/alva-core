#!/usr/bin/env python3
"""Deterministic, zero-model VNext-01 failure localization and path replay."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path


START_HEAD = "8add653f3026ffe24ffdb281888e208368ffa69a"
FROZEN_BINARY_SHA256 = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                yield json.loads(line)


def write_json(path: Path, value: object) -> None:
    path.write_bytes(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2).encode() + b"\n")


def load_runtime(repo: Path):
    pilot = repo / "studies/alva-substrate-studies-v2/pilot-luna-v2"
    import sys
    sys.path.insert(0, str(pilot))
    spec = importlib.util.spec_from_file_location("frozen_run_pilot", pilot / "run_pilot.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def diagnostic_codes(result: dict) -> list[str]:
    stdout = result.get("check", result).get("stdout", "")
    try:
        parsed = json.loads(stdout)
    except (TypeError, json.JSONDecodeError):
        return []
    return sorted({item.get("code", "UNKNOWN") for item in parsed if isinstance(item, dict)})


def normalized_event(event: dict) -> dict:
    result = event["result"]
    return {
        "tool": event["tool"],
        "before_sha256": event["before_sha256"],
        "after_sha256": event["after_sha256"],
        "applied": result.get("applied"),
        "check_status": result.get("check", result).get("status"),
        "diagnostic_codes": diagnostic_codes(result),
    }


def changed_paths(base: Path, target: Path) -> list[str]:
    names = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}
    names |= {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
    return sorted(name for name in names if (base / name).read_bytes() != (target / name).read_bytes())


def tree_equal(a: Path, b: Path) -> bool:
    names = {p.relative_to(a).as_posix() for p in a.rglob("*") if p.is_file()}
    names |= {p.relative_to(b).as_posix() for p in b.rglob("*") if p.is_file()}
    return all((a / n).is_file() and (b / n).is_file() and (a / n).read_bytes() == (b / n).read_bytes() for n in names)


def module_parts(text: str) -> tuple[list[str], str, list[str]]:
    lines = text.splitlines()
    export_index = next(i for i, line in enumerate(lines) if line.strip().startswith("(export "))
    return lines[:export_index], lines[export_index].strip(), lines[export_index + 1:-1]


def module_text(prefix: list[str], export: str, blocks: list[list[str]]) -> str:
    lines = [*prefix, "  " + export]
    for block in blocks:
        lines.extend(block)
    lines.append(")")
    return "\n".join(lines) + "\n"


def bridge_steps(family: str, base: Path, target: Path) -> list[tuple[str, str, str]]:
    p0_logic = (base / "src/logic.alva").read_text(encoding="utf-8")
    final_logic = (target / "src/logic.alva").read_text(encoding="utf-8")
    final_app = (target / "src/app.alva").read_text(encoding="utf-8")
    prefix, p0_export, p0_fn = module_parts(p0_logic)
    _, final_export, final_fn = module_parts(final_logic)
    old_name = re.fullmatch(r"\(export ([^)]+)\)", p0_export).group(1)
    final_name = re.fullmatch(r"\(export ([^)]+)\)", final_export).group(1)
    if family == "rename_edit_conflict":
        bridge = module_text(prefix, f"(export {old_name} {final_name})", [p0_fn, final_fn])
        return [
            ("add_compatibility_target", "src/logic.alva", bridge),
            ("move_call_site", "src/app.alva", final_app),
            ("remove_compatibility_source", "src/logic.alva", final_logic),
        ]
    if family == "signature_callsite_conflict":
        helper_name = final_name + "_with_bias"
        helper_fn = [line.replace(f"(fn {final_name} ", f"(fn {helper_name} ", 1) for line in final_fn]
        bridge_one = module_text(prefix, f"(export {old_name} {helper_name})", [p0_fn, helper_fn])
        app_via_helper = final_app.replace(f"demo.logic.{final_name}", f"demo.logic.{helper_name}")
        bridge_two = module_text(prefix, f"(export {final_name} {helper_name})", [final_fn, helper_fn])
        return [
            ("add_compatibility_target", "src/logic.alva", bridge_one),
            ("move_call_site_to_compatibility_target", "src/app.alva", app_via_helper),
            ("install_final_signature_beside_compatibility_target", "src/logic.alva", bridge_two),
            ("move_call_site_to_final_target", "src/app.alva", final_app),
            ("remove_compatibility_target", "src/logic.alva", final_logic),
        ]
    raise ValueError(f"unsupported family: {family}")


def replay_candidate(runtime_module, binary: Path, candidate: Path) -> dict:
    transform = read_json(candidate / "TRANSFORMATION.json")
    base, target = candidate / "P0", candidate / "Tstar"
    paths = [p for p in changed_paths(base, target) if p == "alva.toml" or p.startswith("src/")]
    permutations = []
    for order in itertools.permutations(paths):
        with tempfile.TemporaryDirectory(prefix="vnext01-direct-") as temp:
            workspace = Path(temp) / "project"
            shutil.copytree(base, workspace)
            runtime = runtime_module.SessionRuntime(workspace, binary, "A")
            events = []
            for path in order:
                result = runtime.execute("apply_text_patch", {"path": path, "content": (target / path).read_text(encoding="utf-8")})
                events.append(normalized_event(runtime.tool_events[-1]))
                if not result.get("applied"):
                    break
            permutations.append({"order": list(order), "events": events, "reached_tstar": tree_equal(workspace, target)})
    with tempfile.TemporaryDirectory(prefix="vnext01-bridge-") as temp:
        workspace = Path(temp) / "project"
        shutil.copytree(base, workspace)
        runtime = runtime_module.SessionRuntime(workspace, binary, "A")
        bridge_events = []
        for label, path, content in bridge_steps(transform["family"], base, target):
            result = runtime.execute("apply_text_patch", {"path": path, "content": content})
            bridge_events.append({"step": label, "path": path, **normalized_event(runtime.tool_events[-1])})
            if not result.get("applied"):
                break
        bridge_reached = tree_equal(workspace, target)
    return {
        "candidate_id": transform["candidate_id"],
        "stratum": transform["stratum"],
        "family": transform["family"],
        "changed_final_paths": paths,
        "direct_final_file_permutations_exhausted": len(permutations),
        "direct_final_file_permutations_reaching_tstar": sum(x["reached_tstar"] for x in permutations),
        "direct_final_file_permutations": permutations,
        "compatibility_bridge": {
            "events": bridge_events,
            "all_steps_accepted": all(x["applied"] for x in bridge_events),
            "reached_tstar": bridge_reached,
        },
    }


def analyze_ss2(task_rows: list[dict], sessions: list[dict]) -> dict:
    tasks = [x for x in task_rows if x["study"] == "SS2-V2"]
    rows = [x for x in sessions if x["study"] == "SS2-V2"]
    by_key = {(x["candidate_id"], x["replicate"], x["arm"]): x for x in rows}
    failures = []
    predicate_sets = Counter()
    failure_strata = Counter()
    for row in rows:
        if row["arm"] != "R" or row.get("outcome") != 0:
            continue
        predicates = row.get("verification", {}).get("predicates", {})
        failed = tuple(sorted(k for k, value in predicates.items() if not value))
        predicate_sets["+".join(failed) or "UNSPECIFIED"] += 1
        failure_strata[f"S{row['stratum']:02d}"] += 1
        paths = []
        aborts = 0
        for item in row.get("history", []):
            if item.get("type") == "function_call" and item.get("name") in {"apply_text_patch", "stage_and_check"}:
                try:
                    paths.append(json.loads(item.get("arguments", "{}"))["path"])
                except (KeyError, TypeError, json.JSONDecodeError):
                    paths.append("UNPARSEABLE")
        for event in row.get("tool_transcript", []):
            result = event.get("result", {})
            if result.get("applied") is False:
                aborts += 1
        matched = {}
        for arm in ("P", "S"):
            other = by_key[(row["candidate_id"], row["replicate"], arm)]
            matched[arm] = {"outcome": other["outcome"], "final_state_sha256": other["final_state_sha256"]}
        failures.append({
            "candidate_id": row["candidate_id"], "stratum": row["stratum"], "replicate": row["replicate"],
            "failed_predicates": list(failed), "compiler_passed": bool(predicates.get("COMPILER")),
            "patch_paths_in_order": paths, "transaction_aborts": aborts,
            "R_final_state_sha256": row["final_state_sha256"], "matched": matched,
        })
    nonzero = [x for x in tasks if x["primary_R_minus_S"] != 0]
    path_patterns = Counter(",".join(x["patch_paths_in_order"]) for x in failures)
    return {
        "tasks": len(tasks),
        "nonzero_paired_tasks": len(nonzero),
        "nonzero_direction_counts": dict(Counter("negative" if x["primary_R_minus_S"] < 0 else "positive" for x in nonzero)),
        "nonzero_by_stratum": dict(sorted(Counter(f"S{x['stratum']:02d}" for x in nonzero).items())),
        "R_failed_sessions": len(failures),
        "R_failed_sessions_by_stratum": dict(sorted(failure_strata.items())),
        "R_failure_predicate_sets": dict(sorted(predicate_sets.items())),
        "R_failures_with_compiler_pass": sum(x["compiler_passed"] for x in failures),
        "R_failures_with_matched_P_pass": sum(x["matched"]["P"]["outcome"] == 1 for x in failures),
        "R_failures_with_matched_S_pass": sum(x["matched"]["S"]["outcome"] == 1 for x in failures),
        "R_failures_with_identical_matched_P_S_hash": sum(x["matched"]["P"]["final_state_sha256"] == x["matched"]["S"]["final_state_sha256"] for x in failures),
        "R_failure_patch_path_patterns": dict(sorted(path_patterns.items())),
        "R_failure_sessions": failures,
        "nonzero_tasks": [{"candidate_id": x["candidate_id"], "stratum": x["stratum"], "arm_scores": x["arm_scores"], "R_minus_S": x["primary_R_minus_S"]} for x in nonzero],
    }


def analyze_ss3(task_rows: list[dict], state_dir: Path) -> dict:
    tasks = [x for x in task_rows if x["study"] == "SS3-V2"]
    states = [read_json(path) for path in sorted(state_dir.glob("*.json"))]
    recovery = [x for x in states if x["arm"] == "A" and x.get("recovery")]
    recovery_cross = Counter()
    predicate_sets = Counter()
    for state in recovery:
        event = state["recovery"].get("event", "UNKNOWN")
        final = "FINAL_CORRECT" if state.get("outcome") == 1 else "FINAL_INCORRECT"
        recovery_cross[f"{event}->{final}"] += 1
        failed = sorted(k for k, value in state.get("verification", {}).get("predicates", {}).items() if not value)
        predicate_sets["+".join(failed) or "NONE"] += 1
    nonzero = [x for x in tasks if x["primary_A_minus_G"] != 0]
    return {
        "tasks": len(tasks),
        "nonzero_paired_tasks": len(nonzero),
        "nonzero_by_stratum": dict(sorted(Counter(f"S{x['stratum']:02d}" for x in nonzero).items())),
        "nonzero_direction_counts": dict(Counter("negative" if x["primary_A_minus_G"] < 0 else "positive" for x in nonzero)),
        "integration_states": len(states),
        "A_states_entering_recovery": len(recovery),
        "A_recovery_successes": sum(x.get("recovery", {}).get("event") == "RECOVERY_SUCCESS" for x in recovery),
        "A_recovery_states_with_compiler_pass": sum(x.get("verification", {}).get("predicates", {}).get("COMPILER") is True for x in recovery),
        "recovery_to_final_cross_tab": dict(sorted(recovery_cross.items())),
        "recovery_final_failure_predicate_sets": dict(sorted(predicate_sets.items())),
        "nonzero_tasks": [{"candidate_id": x["candidate_id"], "stratum": x["stratum"], "conflict_truth": x["conflict_truth"], "arm_scores": x["arm_scores"], "A_minus_G": x["primary_A_minus_G"]} for x in nonzero],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", required=True, type=Path)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--validated-start-head", required=True)
    args = parser.parse_args()
    repo, binary = args.repo_root.resolve(), args.binary.resolve()
    if args.validated_start_head != START_HEAD:
        raise SystemExit("HOLD_VNEXT01_WRONG_START_HEAD")
    binary_sha = sha_file(binary)
    binary_version = subprocess.run([str(binary), "--version"], check=True, text=True, capture_output=True).stdout.strip()
    task_path = repo / "reports/v2/formal-confirmatory-analysis/FORMAL-CONFIRMATORY-TASK-LEVEL.jsonl"
    session_path = repo / "studies/alva-substrate-studies-v2/formal-luna-v2/repair-01/completed-results/FORMAL-SESSION-RESULTS-COMPLETE.jsonl"
    state_dir = repo / "studies/alva-substrate-studies-v2/formal-luna-v2/repair-01/completed-results/integration-state"
    task_rows = list(read_jsonl(task_path))
    sessions = list(read_jsonl(session_path))
    runtime_module = load_runtime(repo)
    candidate_root = repo / "studies/alva-substrate-studies-v2/deterministic-universe/ss3-population-r1/frozen-population/candidates"
    witness_ids = sorted(x["candidate_id"] for x in task_rows if x["study"] == "SS3-V2" and x["stratum"] in {6, 7})
    witnesses = [replay_candidate(runtime_module, binary, candidate_root / candidate_id) for candidate_id in witness_ids]
    result = {
        "schema_version": "alva-vnext-01-failure-localization-v1",
        "status": "COMPLETE_WITH_BINARY_BYTE_LIMITATION" if binary_sha != FROZEN_BINARY_SHA256 else "COMPLETE",
        "scope": "post-V2 developmental diagnosis; no V2 outcome or disposition is changed",
        "start_head": START_HEAD,
        "model_calls": 0,
        "tool_versions": {
            "python": sys.version.split()[0],
            "replay_binary": binary_version,
            "replay_source_commit": "c4bcfb8c092a2e54736b7d7955a63e5dc2d72566",
            "replay_build_command": "cargo +1.89.0 build --release --locked",
        },
        "inputs": {
            "task_level_sha256": sha_file(task_path),
            "session_results_sha256": sha_file(session_path),
            "integration_state_aggregate_sha256": hashlib.sha256(b"".join(canonical({"path": p.name, "sha256": sha_file(p)}) for p in sorted(state_dir.glob("*.json")))).hexdigest(),
            "frozen_runtime_sha256": sha_file(repo / "studies/alva-substrate-studies-v2/pilot-luna-v2/run_pilot.py"),
            "frozen_binary_expected_sha256": FROZEN_BINARY_SHA256,
            "replay_binary_actual_sha256": binary_sha,
            "replay_binary_byte_identical": binary_sha == FROZEN_BINARY_SHA256,
        },
        "ss2": analyze_ss2(task_rows, sessions),
        "ss3": analyze_ss3(task_rows, state_dir),
        "path_witness_summary": {
            "candidates": len(witnesses),
            "by_family": dict(sorted(Counter(x["family"] for x in witnesses).items())),
            "direct_final_file_permutations": sum(x["direct_final_file_permutations_exhausted"] for x in witnesses),
            "direct_final_file_permutations_reaching_tstar": sum(x["direct_final_file_permutations_reaching_tstar"] for x in witnesses),
            "compatibility_bridges_reaching_tstar": sum(x["compatibility_bridge"]["reached_tstar"] for x in witnesses),
            "claim_boundary": "An accepted bridge proves existence under the same frozen per-file operation semantics on the disclosed replay build. Failure of direct final-file permutations does not prove general unreachability or model discoverability.",
        },
    }
    output_dir = Path(__file__).resolve().parent
    write_json(output_dir / "VNext-01-FAILURE-LOCALIZATION.json", result)
    write_json(output_dir / "VNext-01-PATH-WITNESSES.json", {"schema_version": "alva-vnext-01-path-witnesses-v1", "model_calls": 0, "witnesses": witnesses})
    print(json.dumps({"status": result["status"], "ss2_nonzero": result["ss2"]["nonzero_paired_tasks"], "ss3_nonzero": result["ss3"]["nonzero_paired_tasks"], **result["path_witness_summary"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
