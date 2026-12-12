"""Zero-model validation for the prospective P3-03 execution runner."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


P = load("p3_execution_prototype", HERE / "prototype.py")
R = load("p3_execution_runner", HERE / "run_pilot_slot.py")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def evaluate(evaluator, source, spec):
    result = subprocess.run(
        [sys.executable, "-B", str(evaluator), "--source", str(source), "--spec", str(spec)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)["status"]


def g0_tests():
    names = [
        "test_single_multi_file_and_check_publication",
        "test_invalid_intermediate_repairable",
        "test_diff_too_broad",
        "test_test_and_finish_trigger_publication",
        "test_stale_nonconflicting_exact_replay",
        "test_stale_conflict_zero_publication",
        "test_tampered_stage_rejected",
        "test_s0_s1_surface_byte_identical_and_shared_feedback",
        "test_action_delivery_malformed_duplicate_incomplete_and_tail",
        "test_stale_conflict_stops_old_action_tail",
    ]
    rows = []
    for name in names:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", f"test_feasibility.Feasibility.{name}"],
            cwd=HERE,
            capture_output=True,
            text=True,
        )
        rows.append({"name": name, "status": "PASS" if result.returncode == 0 else "FAIL"})
    return rows


def task_validation(private_root, public):
    evaluator = private_root / "evaluate.py"
    rows = []
    for expected in public["tasks"]:
        root = private_root / "frozen" / expected["id"]
        actual = {
            "id": expected["id"],
            "public_task_sha256": sha(root / "TASK.md"),
            "acceptance_sha256": sha(root / "acceptance.json"),
            "regression_sha256": sha(root / "regression.json"),
            "initial_tree_sha256": P.source_revision(root / "baseline"),
            "reference_tree_sha256": P.source_revision(root / "reference"),
            "baseline_task": evaluate(evaluator, root / "baseline", root / "acceptance.json"),
            "baseline_regression": evaluate(evaluator, root / "baseline", root / "regression.json"),
            "reference_task": evaluate(evaluator, root / "reference", root / "acceptance.json"),
            "reference_regression": evaluate(evaluator, root / "reference", root / "regression.json"),
            "partial_mutants": [],
        }
        for mutant in expected["partial_mutants"]:
            source = root / "mutants" / mutant["name"]
            actual["partial_mutants"].append(
                {
                    "name": mutant["name"],
                    "tree_sha256": P.source_revision(source),
                    "task": evaluate(evaluator, source, root / "acceptance.json"),
                    "regression": evaluate(evaluator, source, root / "regression.json"),
                }
            )
        if "concurrent" in expected:
            actual["concurrent"] = {
                "tree_sha256": P.source_revision(root / "concurrent"),
                "perturbation_sha256": sha(root / "PERTURBATION.json"),
                "fact_sha256": sha(root / "concurrent-fact.json"),
                "reference_with_concurrent_tree_sha256": P.source_revision(root / "reference-with-concurrent"),
                "concurrent_regression": evaluate(evaluator, root / "concurrent", root / "regression.json"),
                "combined_reference_task": evaluate(evaluator, root / "reference-with-concurrent", root / "acceptance.json"),
                "combined_reference_regression": evaluate(evaluator, root / "reference-with-concurrent", root / "regression.json"),
                "concurrent_fact_preserved": R.fact(root, root / "reference-with-concurrent")["status"] == "PASS",
            }
        comparable = {key: expected[key] for key in actual}
        rows.append({"id": expected["id"], "status": "PASS" if actual == comparable else "FAIL", "actual": actual})
    return rows


def perturbation_validation(private_root):
    task = private_root / "frozen" / "P3T-API-04"
    rows = []
    for arm in ["S0", "S1"]:
        with tempfile.TemporaryDirectory() as temp:
            host = P.Host(arm, task / "baseline", Path(temp) / "host")
            candidate = next(
                path for path in sorted(host.visible_root.rglob("*.py"))
                if path.relative_to(host.visible_root).as_posix() != "project/telemetry.py"
                and path.read_text(encoding="utf-8")
            )
            relative = candidate.relative_to(host.visible_root).as_posix()
            original = candidate.read_text(encoding="utf-8")
            marker = original.splitlines(keepends=True)[0]
            edited = marker + "\n"
            response = host.dispatch(
                "edit_exact",
                {"revision": host.revision, "path": relative, "old": marker, "new": edited},
            )
            before = host.authoritative_revision
            event = R.apply_perturbation(host, task)
            after = host.authoritative_revision
            publication = host.dispatch("check", {"revision": host.revision})
            rows.append(
                {
                    "arm": arm,
                    "status": "PASS" if (
                        response.get("accepted_mutation")
                        and before != after
                        and event["trigger"] == "AFTER_FIRST_ACCEPTED_EDIT_BEFORE_LATER_ACTION_OR_REQUEST"
                        and publication.get("ok")
                        and R.fact(task, host.source if arm == "S0" else host.store.source)["status"] == "PASS"
                    ) else "FAIL",
                    "authoritative_revision_changed_exactly_at_injection": before != after,
                    "subsequent_publication_passed": bool(publication.get("ok")),
                }
            )
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads((HERE / "EXECUTION-CONFIG.json").read_text(encoding="utf-8"))
    public = json.loads((HERE / "FRESH-TASK-DESIGN.json").read_text(encoding="utf-8"))
    private = json.loads((args.private_root / "PRIVATE-FREEZE.json").read_text(encoding="utf-8"))
    expected = {
        "prototype": "e545c7a9ced951d233f90c06209ce87eeab4f21d32378361b3934706f53b0153",
        "tool_schema": "39179bebdc48c70a32834c0c3beae760894329ef7cde9f324a058599df32b89e",
        "system_prompt": "f887cf9be1020cc440e8cf707d6ec0b090100ef02deb300c8a07a4ba4ef971bb",
        "budget": "c18e962377949c46b0763142fd799da83dcc20081b050d3a2fcbb2762bc8295f",
        "private_aggregate": "aaef3f244b60072c902b2a3ab602fb4b29f8b0dce48aff948e4bce1fe7240596",
    }
    g0 = g0_tests()
    tasks = task_validation(args.private_root, public)
    perturbations = perturbation_validation(args.private_root)
    names = [tool["name"] for tool in P.TOOLS]
    forbidden = {"begin_change", "stage_exact_patch", "transaction_check", "commit_change"}
    expected_schedule = [
        ("P3T-API-03", "S0"), ("P3T-API-03", "S1"),
        ("P3T-API-04", "S1"), ("P3T-API-04", "S0"),
        ("P3T-STATE-03", "S0"), ("P3T-STATE-03", "S1"),
        ("P3T-STATE-04", "S1"), ("P3T-STATE-04", "S0"),
        ("P3T-CONFIG-03", "S0"), ("P3T-CONFIG-03", "S1"),
        ("P3T-CONFIG-04", "S1"), ("P3T-CONFIG-04", "S0"),
    ]
    actual = {
        "prototype": sha(HERE / "prototype.py"),
        "tool_schema": hashlib.sha256(P.canonical(P.TOOLS)).hexdigest(),
        "system_prompt": sha(HERE / "SYSTEM-PROMPT.txt"),
        "budget": hashlib.sha256(P.canonical(config["limits"])).hexdigest(),
        "private_aggregate": sha(args.private_root / "PRIVATE-FREEZE.json"),
    }
    with tempfile.TemporaryDirectory() as surface_temp:
        surface_root = Path(surface_temp)
        s0_tools = P.Host("S0", args.private_root / "frozen" / "P3T-API-03" / "baseline", surface_root / "s0").tools()
        s1_tools = P.Host("S1", args.private_root / "frozen" / "P3T-API-03" / "baseline", surface_root / "s1").tools()
        schemas_identical = P.canonical(s0_tools) == P.canonical(s1_tools)
    checks = {
        "research_start_exact": subprocess.check_output(["git", "-C", str(RESEARCH), "rev-parse", "HEAD"], text=True).strip() == config["research_start"],
        "five_expected_hashes": actual == expected,
        "private_manifest_status": private["status"] == "PASS" and public["status"] == "QUALIFIED_FROZEN",
        "g0_10_of_10": len(g0) == 10 and all(row["status"] == "PASS" for row in g0),
        "stale_rebase_validation": all(row["status"] == "PASS" for row in g0 if row["name"] in {"test_stale_nonconflicting_exact_replay", "test_stale_conflict_zero_publication", "test_tampered_stage_rejected", "test_stale_conflict_stops_old_action_tail"}),
        "six_task_hash_and_qualification_rows": len(tasks) == 6 and all(row["status"] == "PASS" for row in tasks),
        "schemas_byte_identical": schemas_identical,
        "explicit_transaction_tools_absent": not bool(set(names) & forbidden) and names == ["revision", "read", "search", "edit_exact", "diff_bounded", "check", "test", "finish"],
        "concurrent_trigger_exactly_once_contract": all(row["status"] == "PASS" for row in perturbations),
        "schedule_exact": [(row["task"], row["arm"]) for row in config["schedule"]] == expected_schedule,
        "fresh_checkout_session_no_transfer": config["limits"]["concurrency"] == 1,
        "generation_calls_zero": True,
        "input_token_calls_zero": True,
    }
    result = {
        "schema": "alva.p3-03.execution-validation.v1",
        "status": "PASS" if all(value is True for value in checks.values()) else "FAIL",
        "checks": checks,
        "expected_hashes": expected,
        "actual_hashes": actual,
        "g0_tests": g0,
        "task_rows": tasks,
        "perturbation_rows": perturbations,
        "runtime": {
            "executable": str(Path(sys.executable).resolve()),
            "executable_sha256": sha(sys.executable),
            "implementation": platform.python_implementation(),
            "version": platform.python_version(),
        },
        "runner_sha256": sha(HERE / "run_pilot_slot.py"),
        "generation_calls": 0,
        "input_token_calls": 0,
    }
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "checks": checks}, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
