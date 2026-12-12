"""Validate frozen inputs before execution and complete outputs after closure."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from runtime import CORE, HERE, REPO, RR005, sha_bytes


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("pre", "final"), required=True)
    args = parser.parse_args()
    bindings = json.loads((HERE / "INPUT-BINDINGS.json").read_text(encoding="utf-8"))
    checks = {}
    checks["required_start_ancestor"] = subprocess.run(["git", "-C", str(REPO), "merge-base", "--is-ancestor", bindings["required_start"], "HEAD"]).returncode == 0
    checks["branch_exact"] = git(REPO, "branch", "--show-current") == bindings["branch"]
    checks["core_clean"] = git(CORE, "status", "--porcelain=v1") == ""
    checks["inherited_hashes_exact"] = all(sha_bytes((REPO / p).read_bytes()) == h for p, h in bindings["inherited_input_hashes"].items())
    checks["execution_code_hashes_exact"] = all(sha_bytes((REPO / p).read_bytes()) == h for p, h in bindings["execution_code_hashes"].items())
    pre = json.loads((HERE / "PREEXEC-VALIDATION.json").read_text(encoding="utf-8"))
    checks["preexec_gate_pass"] = pre["status"] == "PASS" and all(pre["checks"].values())
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))
    checks["schedule_48_unique"] = len(schedule["schedule"]) == 48 and len({x["slot"] for x in schedule["schedule"]}) == 48
    checks["population_24_complete_pairs"] = len({x["task_id"] for x in schedule["schedule"]}) == 24 and all({x["arm"] for x in schedule["schedule"] if x["task_id"] == task} == {"A0", "A1"} for task in {x["task_id"] for x in schedule["schedule"]})
    checks["no_replacement_in_schedule"] = all(not x["replacement"] for x in schedule["schedule"])
    checks["provider_generation_calls_pre_zero"] = args.phase == "final" or pre["provider_model_generation_calls"] == 0

    if args.phase == "final":
        required = ["RAW-ARCHIVE-MANIFEST.json", "SLOT-RESULTS.json", "PAIRED-RESULTS.json", "PRIMARY-RESULTS.json",
                    "MECHANISM-METRICS.json", "SAFETY-METRICS.json", "COST-METRICS.json", "ARM-EQUIVALENCE-AUDIT.json", "FINAL-STATUS.md"]
        checks["all_final_outputs_present"] = all((HERE / p).is_file() for p in required)
        slots = json.loads((HERE / "SLOT-RESULTS.json").read_text(encoding="utf-8"))["slots"]
        pairs = json.loads((HERE / "PAIRED-RESULTS.json").read_text(encoding="utf-8"))
        primary = json.loads((HERE / "PRIMARY-RESULTS.json").read_text(encoding="utf-8"))
        safety = json.loads((HERE / "SAFETY-METRICS.json").read_text(encoding="utf-8"))
        cost = json.loads((HERE / "COST-METRICS.json").read_text(encoding="utf-8"))
        manifest = json.loads((HERE / "RAW-ARCHIVE-MANIFEST.json").read_text(encoding="utf-8"))
        equivalence = json.loads((HERE / "ARM-EQUIVALENCE-AUDIT.json").read_text(encoding="utf-8"))
        checks["48_slots_accounted"] = len(slots) == 48 and {x["slot"] for x in slots} == set(range(1, 49))
        checks["24_complete_pairs"] = len(pairs["pairs"]) == 24
        checks["paired_transitions_sum_24"] = sum(pairs["transition_counts"].values()) == 24
        checks["primary_endpoint_recomputable"] = all(x["final"]["FINAL_JOINT_INTENT_CORRECT"] == (x["final"]["original_intent"] and x["final"]["concurrent_intent"] and x["final"]["compiler_check"] and x["final"]["public_verifier"]) for x in slots)
        recomputed = {arm: sum(x["final"]["FINAL_JOINT_INTENT_CORRECT"] for x in slots if x["arm"] == arm and x["scientifically_valid"]) for arm in ("A0", "A1")}
        checks["primary_counts_reconcile"] = recomputed == {"A0": primary["A0_final_correct"], "A1": primary["A1_final_correct"]}
        checks["utility_gate_deterministic"] = primary["utility_gate"]["pass"] == all(primary["utility_gate"]["checks"].values())
        checks["harm_gate_deterministic"] = primary["harm_gate"]["triggered"] == any(primary["harm_gate"]["checks"].values())
        checks["safety_totals_reconcile"] = all(safety["by_arm"][arm][key] == sum(bool(x["safety"][key]) for x in slots if x["arm"] == arm and x["scientifically_valid"]) for arm in ("A0", "A1") for key in safety["by_arm"][arm])
        checks["cost_totals_reconcile"] = all(cost["by_arm"][arm][metric] == sum(x["metrics"][source] for x in slots if x["arm"] == arm and x["scientifically_valid"]) for arm in ("A0", "A1") for metric, source in (("generation_requests", "generation_requests"), ("input_token_calls", "input_token_calls"), ("model_tool_calls", "model_tool_calls"), ("provider_input_tokens", "actual_input_tokens"), ("provider_cached_input_tokens", "actual_cached_input_tokens"), ("provider_output_tokens", "actual_output_tokens"), ("provider_total_tokens", "actual_total_tokens")))
        checks["raw_archive_complete"] = manifest["slot_directories"] == 48 and manifest["summary_files"] == 48 and manifest["file_count"] > 48
        checks["arm_equivalence"] = all(equivalence[k] for k in ("all_initial_source_equal", "all_initial_revision_equal", "same_internal_witness_path", "A0_private_witness_not_agent_visible", "treatment_adds_no_mutation_capability"))
        checks["no_task_replacement"] = all(not x.get("replacement", False) for x in slots)
        checks["hidden_reference_agent_access_zero"] = all(x.get("no_hidden_reference_agent_access", True) for x in slots)
    status = "PASS" if all(checks.values()) else "FAIL"
    outputs = {}
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name not in {"VALIDATION.json", ".gitignore"}:
            outputs[path.name] = {"bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    result = {"schema": "alva.rr01.validation.v1", "phase": args.phase, "status": status,
              "checks": checks, "provider_model_generation_calls": 0 if args.phase == "pre" else sum(json.loads((HERE / "COST-METRICS.json").read_text())["by_arm"][a]["generation_requests"] for a in ("A0", "A1")),
              "formal_runs": 0, "outputs": outputs}
    (HERE / "VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"phase": args.phase, "status": status, "checks": len(checks)}))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
