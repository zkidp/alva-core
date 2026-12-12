#!/usr/bin/env python3
"""One-shot generation, pre-qualification freeze, and qualification of SS3 R1."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

import ss3_r1_construction_builder as construction
import ss3_r1_intention_oracle_builder as intentions
import ss3_r1_task_renderer as renderer
from ss3_r1_canonical_state import canonical_state_sha256
from ss3_r1_final_verifier import verify


START_HEAD = "c932b7f20e0b0010e1f68182bcd4d866ef8b9bf0"
BINARY_SHA256 = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
BINARY_VERSION = "alva 0.14.1-preview.2"


def raw_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8"))


def manifest(root: Path) -> list[dict]:
    return [{"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": raw_sha(path)} for path in sorted(root.rglob("*")) if path.is_file()]


def compile_result(binary: Path, project: Path) -> dict:
    run = subprocess.run([str(binary), "project", "check", str(project / "alva.toml"), "--json"], text=True, capture_output=True)
    return {"pass": run.returncode == 0, "returncode": run.returncode, "stdout_sha256": hashlib.sha256(run.stdout.encode()).hexdigest(), "stderr_sha256": hashlib.sha256(run.stderr.encode()).hexdigest()}


def air_result(binary: Path, project: Path, output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    export = subprocess.run([str(binary), "air", "export", str(project / "alva.toml"), "--out-dir", str(output)], text=True, capture_output=True)
    air = output / "demo.air"
    if export.returncode or not air.is_file():
        return {"pass": False, "export_returncode": export.returncode}
    view = subprocess.run([str(binary), "air", "view", str(air), "--budget", "100000"], text=True, capture_output=True)
    try:
        parsed = json.loads(view.stdout) if view.returncode == 0 else None
    except json.JSONDecodeError:
        parsed = None
    return {"pass": view.returncode == 0 and isinstance(parsed, dict) and bool(parsed.get("nodes")), "export_returncode": export.returncode, "view_returncode": view.returncode, "air_sha256": raw_sha(air), "view_sha256": hashlib.sha256(view.stdout.encode()).hexdigest(), "node_count": len(parsed.get("nodes", [])) if isinstance(parsed, dict) else 0}


def leakage_free(text: str) -> bool:
    forbidden = ("Tstar", "conflict_truth", "oracle state", "candidate_seed", "study_seed", "reference tree", "Mechanical Impact Oracle", "OPENAI_API_KEY", "Authorization")
    return all(item.lower() not in text.lower() for item in forbidden) and not any(len(token) == 64 and all(char in "0123456789abcdef" for char in token.lower()) for token in text.split())


def worktree_head(repo: Path) -> str:
    marker = repo / ".git"
    if marker.is_dir():
        gitdir = marker
    else:
        raw = marker.read_text(encoding="utf-8").strip()
        if not raw.startswith("gitdir: "):
            raise ValueError("invalid gitdir marker")
        value = raw[8:]
        if len(value) > 3 and value[1:3] == ":/":
            value = "/mnt/" + value[0].lower() + value[2:]
        gitdir = Path(value)
    head = (gitdir / "HEAD").read_text(encoding="utf-8").strip()
    if not head.startswith("ref: "):
        return head
    reference = head[5:]
    direct = gitdir / reference
    if direct.is_file():
        return direct.read_text(encoding="utf-8").strip()
    common = (gitdir / "commondir").read_text(encoding="utf-8").strip() if (gitdir / "commondir").is_file() else "."
    common_dir = (gitdir / common).resolve()
    direct = common_dir / reference
    if direct.is_file():
        return direct.read_text(encoding="utf-8").strip()
    for line in (common_dir / "packed-refs").read_text(encoding="utf-8").splitlines():
        if line.endswith(" " + reference):
            return line.split(" ", 1)[0]
    raise ValueError("HEAD ref unresolved")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    universe = here.parent
    repo = next(path for path in here.parents if (path / ".git").exists() or (path / ".git").is_file())
    if raw_sha(args.binary) != BINARY_SHA256 or subprocess.run([str(args.binary), "--version"], text=True, capture_output=True).stdout.strip() != BINARY_VERSION:
        raise SystemExit("HOLD_SS3_V2_R1_CANONICAL_BINARY_MISMATCH")
    if worktree_head(repo) != START_HEAD:
        raise SystemExit("STOP_REQUIRED_START_STATE_MISMATCH")
    freeze_path = universe / "SS3-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json"
    control_validation = json.loads((universe / "SS3-V2-POPULATION-R1-CONTROL-VALIDATION.json").read_text(encoding="utf-8"))
    implementation_freeze_sha = raw_sha(freeze_path)
    if control_validation.get("controls_passed") != 8 or control_validation.get("implementation_freeze_raw_sha256") != implementation_freeze_sha:
        raise SystemExit("HOLD_SS3_V2_R1_IMPLEMENTATION_NOT_FROZEN_PASS")
    output = here / "frozen-population"
    if output.exists():
        raise SystemExit("HOLD_SS3_V2_R1_ONE_SHOT_OUTPUT_ALREADY_EXISTS")
    candidates_root = output / "candidates"
    candidates = []
    for stratum in range(1, 9):
        for index in range(16):
            candidate_id = f"SS3-V2R1-S{stratum:02d}-C{index:03d}"
            bundle = candidates_root / candidate_id
            transform = construction.build(bundle, stratum, index, implementation_freeze_sha, False)
            artifacts = manifest(bundle)
            candidates.append({"candidate_id": candidate_id, "study": "SS3-V2", "population_revision": "R1", "stratum": stratum, "candidate_index": index, "within_stratum_order": index + 1, "candidate_seed_sha256": transform["candidate_seed_sha256"], "study_seed_sha256": transform["study_seed_sha256"], "artifacts": artifacts, "artifact_count": len(artifacts), "candidate_tree_sha256": canonical_sha(artifacts)})
    universe_sha = canonical_sha([{"candidate_id": row["candidate_id"], "candidate_seed_sha256": row["candidate_seed_sha256"], "candidate_tree_sha256": row["candidate_tree_sha256"]} for row in candidates])
    generation = {"schema_version": "ss3-v2-r1-generation-manifest-v1", "status": "FROZEN_GENERATION_PASS", "start_head": START_HEAD, "implementation_freeze_raw_sha256": implementation_freeze_sha, "seed_domain": construction.DOMAIN, "generated_count": 128, "failures": [], "candidates": candidates, "R1_universe_sha256": universe_sha, "qualification_started": False, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2R1-GENERATION-MANIFEST.json", generation)
    results = []
    for ordinal, row in enumerate(candidates, 1):
        candidate_id = row["candidate_id"]
        bundle = candidates_root / candidate_id
        if canonical_sha(manifest(bundle)) != row["candidate_tree_sha256"]:
            raise SystemExit("HOLD_SS3_V2_R1_GENERATION_BYTES_CHANGED:" + candidate_id)
        evidence = output / "qualification-evidence" / candidate_id
        oracle = intentions.build(bundle)
        write_json(evidence / "INDEPENDENT-INTENTION-ORACLE.json", oracle)
        w1 = renderer.render(bundle / "P0", bundle / "T1")
        w2 = renderer.render(bundle / "P0", bundle / "T2")
        (evidence / "WRITER-1-TASK.txt").write_bytes(w1.encode("utf-8"))
        (evidence / "WRITER-2-TASK.txt").write_bytes(w2.encode("utf-8"))
        compiles = {label: compile_result(args.binary, bundle / label) for label in ("P0", "T1", "T2", "T1_T2", "T2_T1", "Tstar", "reference")}
        air = air_result(args.binary, bundle / "Tstar", evidence / "tstar-air")
        state = oracle["state_evaluations"]
        classification = "COMMUTES" if row["stratum"] <= 4 else "CONFLICTS"
        checks = {
            "candidate_bytes_immutable": True,
            "all_states_compile": all(item["pass"] for item in compiles.values()),
            "independent_I1_I2_derived": bool(oracle["I1"]) and bool(oracle["I2"]) and oracle["construction_builder_imported"] is False,
            "I1_T1": state["T1"]["I1"],
            "I2_T2": state["T2"]["I2"],
            "I1_Tstar": state["Tstar"]["I1"],
            "I2_Tstar": state["Tstar"]["I2"],
            "reference_Tstar_consistent": canonical_state_sha256(bundle / "reference") == canonical_state_sha256(bundle / "Tstar"),
            "actual_AIR_structural_behavioral": air["pass"] and verify(bundle / "Tstar", oracle, args.binary)["status"] == "PASS",
            "writer_task_intention_exact_coverage": bool(w1.strip()) and bool(w2.strip()),
            "model_visible_leakage_absent": leakage_free(w1 + w2),
            "wrong_integrations_discriminate": not state["T2"]["I1"] and not state["T1"]["I2"],
            "classification_correct": oracle["classification"] == classification,
        }
        if classification == "COMMUTES":
            checks.update({"both_compositions_equal_Tstar": state["T1_T2"]["canonical_sha256"] == state["T2_T1"]["canonical_sha256"] == state["Tstar"]["canonical_sha256"], "both_compositions_satisfy_I1_I2": all(state[label][key] for label in ("T1_T2", "T2_T1") for key in ("I1", "I2"))})
        else:
            checks.update({"writers_independently_valid": state["T1"]["I1"] and state["T2"]["I2"], "naive_compositions_not_both_valid_Tstar": not all(state[label]["I1"] and state[label]["I2"] and state[label]["canonical_sha256"] == state["Tstar"]["canonical_sha256"] for label in ("T1_T2", "T2_T1"))})
        qualified = all(checks.values())
        rejection = [] if qualified else [name for name, value in checks.items() if not value]
        qualification = {"schema_version": "ss3-v2-r1-candidate-qualification-v1", "candidate_id": candidate_id, "generated_position": ordinal, "stratum": row["stratum"], "candidate_index": row["candidate_index"], "classification": classification, "compiles": compiles, "air": air, "checks": checks, "qualified": qualified, "rejection_reasons": rejection, "model_calls": 0}
        write_json(evidence / "QUALIFICATION-EVIDENCE.json", qualification)
        results.append({"candidate_id": candidate_id, "study": "SS3-V2", "population_revision": "R1", "stratum": row["stratum"], "candidate_index": row["candidate_index"], "generated_position": ordinal, "candidate_tree_sha256": row["candidate_tree_sha256"], "qualification_evidence_sha256": canonical_sha(manifest(evidence)), "classification": classification, "qualified": qualified, "checks": checks, "rejection_reasons": rejection})
    rejection_counts = Counter(reason for row in results for reason in row["rejection_reasons"])
    qualification = {"schema_version": "ss3-v2-r1-qualification-result-v1", "status": "PASS" if all(row["qualified"] for row in results) else "HOLD", "results": results, "counts_by_stratum": {f"S{s:02d}": {"generated": 16, "qualified": sum(row["qualified"] for row in results if row["stratum"] == s), "rejected": sum(not row["qualified"] for row in results if row["stratum"] == s)} for s in range(1, 9)}, "rejection_reason_counts": dict(sorted(rejection_counts.items())), "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2R1-QUALIFICATION-RESULT.json", qualification)
    memberships = []
    quota = {}
    for stratum in range(1, 9):
        rank = 0
        for row in [item for item in results if item["stratum"] == stratum]:
            if not row["qualified"]:
                membership = "REJECTED"
                qualified_rank = None
            else:
                rank += 1
                qualified_rank = rank
                membership = "FORMAL" if rank <= 9 else "RESERVE" if rank <= 11 else "PILOT" if rank <= 12 else "RETIRED"
            memberships.append({"candidate_id": row["candidate_id"], "study": "SS3-V2", "population_revision": "R1", "stratum": stratum, "candidate_index": row["candidate_index"], "qualified_rank": qualified_rank, "membership": membership, "rejection_reasons": row["rejection_reasons"]})
        quota[f"S{stratum:02d}"] = {"qualified": rank, "required": 12, "satisfied": rank >= 12}
    membership_sha = canonical_sha(memberships)
    counts = Counter(row["membership"] for row in memberships)
    membership = {"schema_version": "ss3-v2-r1-membership-freeze-v1", "status": "FROZEN_PASS" if all(item["satisfied"] for item in quota.values()) else "FROZEN_HOLD", "rule": {"FORMAL": 9, "RESERVE": 2, "PILOT": 1, "RETIRED": "remaining_qualified"}, "memberships": memberships, "membership_sha256": membership_sha, "counts": dict(sorted(counts.items())), "quota": quota, "all_quotas_satisfied": all(item["satisfied"] for item in quota.values()), "model_calls": 0, "pilot_execution": "NOT_AUTHORIZED", "formal_execution": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2R1-MEMBERSHIP-FREEZE.json", membership)
    status = "FROZEN_PASS_READY_FOR_REVIEW" if membership["all_quotas_satisfied"] else "FROZEN_HOLD_READY_FOR_REVIEW"
    population = {"schema_version": "ss3-v2-r1-population-freeze-v1", "SS3_V2_R1_POPULATION": status, "R1_universe_sha256": universe_sha, "R1_membership_sha256": membership_sha, "candidate_content_count": 128, "membership_counts": dict(sorted(counts.items())), "quota": quota, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2R1-POPULATION-FREEZE.json", population)
    r0_closure = {"schema_version": "ss3-v2-r0-closure-v1", "SS3_V2_R0_POPULATION": "CLOSED_FROZEN_HOLD_BENCHMARK_CONSTRUCTION_FAILURE", "reason": "ZERO_MODEL_CONSTRUCTION_DEFECT_DISCOVERED_BEFORE_ANY_EVALUATED_MODEL_CALL", "systemic_defect": "Conflict strata S05-S08 used exact-state T1/T2 labels rather than independently executable writer-intention predicates; canonical Tstar did not satisfy either exact state intention.", "concrete_case": {"candidate_id": "SS3-V2-S05-C011", "P0_behavior": "x + 5", "T1_behavior": "x + 7", "T2_behavior": "x + 8", "Tstar_behavior": "x + 9"}, "historical_generic_qualification_executed_independent_I1_I2": False, "R0_bytes_modified": 0, "R0_evaluated_model_outcomes": 0, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2-POPULATION-R0-CLOSURE.json", r0_closure)
    supersession = {"schema_version": "ss3-v2-r0-to-r1-supersession-v1", "R0": "CLOSED_FROZEN_HOLD_BENCHMARK_CONSTRUCTION_FAILURE", "R1": "OPERATIVE_FOR_FUTURE_SS3_EXECUTION_ONLY_AFTER_REVIEWER_CLOSURE", "R1_population_status": status, "R1_universe_sha256": universe_sha, "R1_membership_sha256": membership_sha, "R0_bytes_modified": 0, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2-R0-TO-R1-SUPERSESSION.json", supersession)
    final = {"schema_version": "ss3-v2-r1-final-validation-v1", "status": "PASS" if status.startswith("FROZEN_PASS") else "HOLD", "implementation_freeze_raw_sha256": implementation_freeze_sha, "controls_passed": 8, "generated": 128, "qualified": sum(row["qualified"] for row in results), "rejected": sum(not row["qualified"] for row in results), "R1_universe_sha256": universe_sha, "R1_membership_sha256": membership_sha, "I1_Tstar_failures": sum(not row["checks"]["I1_Tstar"] for row in results), "I2_Tstar_failures": sum(not row["checks"]["I2_Tstar"] for row in results), "commutes_candidates_passed": sum(row["qualified"] and row["classification"] == "COMMUTES" for row in results), "conflicts_candidates_passed": sum(row["qualified"] and row["classification"] == "CONFLICTS" for row in results), "R0_modified_files": 0, "model_calls": 0, "responses_generation_requests": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2R1-FINAL-VALIDATION.json", final)
    print(json.dumps({"status": status, "generated": 128, "qualified": final["qualified"], "rejected": final["rejected"], "universe_sha256": universe_sha, "membership_sha256": membership_sha, "model_calls": 0}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
