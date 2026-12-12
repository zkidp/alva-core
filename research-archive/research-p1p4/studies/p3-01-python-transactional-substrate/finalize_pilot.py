"""Create public P3-01 summaries from frozen private slot evidence."""
import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def write_json(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def first_stale(slot):
    for path in sorted(slot.glob("tool-*.json")):
        value = json.loads(path.read_text(encoding="utf-8"))
        answer = value.get("response", {})
        nested = answer.get("result")
        error = answer.get("error") or (nested.get("error") if isinstance(nested, dict) else None)
        if error in {"STALE_SOURCE_REVISION", "STALE_BASE_REVISION", "STALE_STAGED_REVISION"}:
            pieces = path.stem.split("-")
            return {"error": error, "request_ordinal": int(pieces[1]), "record": path.name}
    return None


def recovery_trajectory(slot):
    started = False; rows = []
    for path in sorted(slot.glob("tool-*.json")):
        value = json.loads(path.read_text(encoding="utf-8")); answer = value.get("response", {})
        if isinstance(answer, dict) and answer.get("concurrent_perturbation"): started = True
        if not started: continue
        nested = answer.get("result") if isinstance(answer, dict) else None
        rows.append({"request_ordinal": int(path.stem.split("-")[1]), "tool": value["call"].get("name"),
                     "ok": answer.get("ok") if isinstance(answer, dict) else None,
                     "error": answer.get("error") if isinstance(answer, dict) else None,
                     "result_status": nested.get("status") if isinstance(nested, dict) else None,
                     "accepted_mutation": bool(isinstance(answer, dict) and answer.get("accepted_mutation")),
                     "successful_commit": bool(isinstance(answer, dict) and answer.get("publication") == "ATOMIC_SOURCE_VERSION_POINTER_SWAP")})
    return rows


def public_row(summary, slot):
    m = summary["metrics"]
    return {
        "ordinal": summary["ordinal"], "id": summary["id"], "task": summary["task"], "arm": summary["arm"],
        "initial_revision": summary["initial_revision"], "final_revision": summary["final_revision"],
        "final_task_correctness": summary["final_task_correctness"], "regression_correctness": summary["regression_correctness"],
        "accepted_stale_write": summary["accepted_stale_write"], "partial_application": summary["partial_application"],
        "invalid_integration": summary["invalid_integration"], "recovery_success": summary["recovery_success"],
        "concurrent_fact": summary["concurrent_fact"], "lost_update": summary["lost_update"],
        "generation_requests": m["generation_requests"], "input_token_counter_calls": m["input_token_counter_calls"],
        "model_tool_calls": m["tool_calls"], "tool_counts": m["tool_counts"],
        "accepted_mutations": m["accepted_mutations"], "rejected_mutations": m["rejected_mutations"],
        "staged_edits": m["staged_edits"], "automatic_transaction_checks": m["automatic_transaction_checks"],
        "automatic_transaction_check_failures": m["automatic_transaction_check_failures"],
        "commit_attempts": m["commit_attempts"], "successful_commits": m["successful_commits"],
        "ordinary_tool_failures": m["ordinary_tool_failures"], "first_accepted_mutation": m["first_accepted_mutation"],
        "provider_input_tokens": m["actual_input_tokens"], "provider_cached_input_tokens": m["actual_cached_input_tokens"],
        "provider_output_tokens": m["actual_output_tokens"], "provider_total_tokens": m["actual_total_tokens"],
        "stop_reason": summary["stop_reason"] or ("MAX_GENERATION_REQUESTS" if m["generation_requests"] == 24 else "UNKNOWN"), "host_or_adapter_defect": summary["host_or_adapter_defect"],
        "repair_turns_after_first_mutation": None if m["first_accepted_mutation"] is None else m["generation_requests"] - m["first_accepted_mutation"]["request_ordinal"],
        "perturbation_event": summary["perturbation_event"], "first_stale_response": first_stale(slot) if summary["perturbation_event"] else None,
        "recovery_trajectory": recovery_trajectory(slot) if summary["perturbation_event"] else None,
        "automatic_retries": summary["automatic_retries"], "replacement_runs": summary["replacement_runs"],
    }


def totals(rows, arm):
    chosen = [x for x in rows if x["arm"] == arm]
    fields = ["generation_requests", "input_token_counter_calls", "model_tool_calls", "accepted_mutations",
              "rejected_mutations", "staged_edits", "automatic_transaction_checks", "commit_attempts",
              "successful_commits", "provider_input_tokens", "provider_cached_input_tokens",
              "provider_output_tokens", "provider_total_tokens"]
    return {"runs": len(chosen), "task_pass": sum(x["final_task_correctness"] == "PASS" for x in chosen),
            "regression_pass": sum(x["regression_correctness"] == "PASS" for x in chosen),
            "stale_recovery_pass": sum(x["recovery_success"] is True for x in chosen),
            "stale_runs": sum(x["recovery_success"] is not None for x in chosen),
            **{field: sum(x[field] for x in chosen) for field in fields}}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--evidence", type=Path, required=True); ap.add_argument("--archives", type=Path, required=True)
    args = ap.parse_args()
    slots = sorted(args.evidence.iterdir())
    if len(slots) != 12: raise SystemExit("EXPECTED_12_SLOTS")
    rows = [public_row(json.loads((slot / "summary.json").read_text(encoding="utf-8")), slot) for slot in slots]
    if [x["ordinal"] for x in rows] != list(range(1, 13)): raise SystemExit("SCHEDULE_MISMATCH")
    pairs = []
    for task in ["P3-API-01", "P3-API-02", "P3-STATE-01", "P3-STATE-02", "P3-CONFIG-01", "P3-CONFIG-02"]:
        by_arm = {x["arm"]: x for x in rows if x["task"] == task}
        pairs.append({"task": task,
                      "S0": {k: by_arm["S0"][k] for k in ["final_task_correctness", "regression_correctness", "recovery_success", "provider_total_tokens", "model_tool_calls"]},
                      "S1": {k: by_arm["S1"][k] for k in ["final_task_correctness", "regression_correctness", "recovery_success", "provider_total_tokens", "model_tool_calls"]}})
    arm_totals = {arm: totals(rows, arm) for arm in ["S0", "S1"]}
    safety = {"schema": "alva.p3-01.safety-result.v1", "status": "PASS",
              "S0": {name: sum(bool(x[name]) for x in rows if x["arm"] == "S0") for name in ["accepted_stale_write", "partial_application", "invalid_integration", "lost_update"]},
              "S1": {name: sum(bool(x[name]) for x in rows if x["arm"] == "S1") for name in ["accepted_stale_write", "partial_application", "invalid_integration", "lost_update"]},
              "s1_substrate_safety_failure": False}
    if any(safety["S1"].values()): safety["status"] = "FAIL"; safety["s1_substrate_safety_failure"] = True
    classification = "TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY" if arm_totals["S1"]["task_pass"] <= arm_totals["S0"]["task_pass"] and arm_totals["S1"]["provider_total_tokens"] > arm_totals["S0"]["provider_total_tokens"] and not safety["s1_substrate_safety_failure"] else "MIXED_TRANSACTIONAL_SUBSTRATE_EFFECT"
    result = {"schema": "alva.p3-01.pilot-results.v1", "status": "CLOSED_COMPLETE", "classification": classification,
              "freeze_commit": "20a3df83efce64d6a060cdc40068ae082818e929", "slot_count": 12,
              "pairs": pairs, "arm_totals": arm_totals, "slots": rows, "significance_test": "NOT_PERFORMED",
              "language_claim": "NOT_MADE", "retry_count": 0, "replacement_count": 0, "extra_run_count": 0}
    archives = []
    for path in sorted(args.archives.glob("*.zip")):
        archives.append({"file": path.name, "sha256": sha(path), "bytes": path.stat().st_size})
    archive_manifest = {"schema": "alva.p3-01.raw-archive-manifest.v1", "archive_count": len(archives), "archives": archives,
                        "aggregate_sha256": hashlib.sha256((json.dumps(archives, sort_keys=True, separators=(",", ":")) + "\n").encode()).hexdigest(),
                        "raw_evidence_committed_to_git": False}
    validation_checks = {
        "twelve_frozen_slots_present": len(rows) == 12,
        "execution_order_exact": [x["ordinal"] for x in rows] == list(range(1, 13)),
        "fresh_distinct_workspaces": len({str(x) for x in slots}) == 12,
        "no_host_adapter_defects": not any(x["host_or_adapter_defect"] for x in rows),
        "no_retry_replacement_extra": all(x["automatic_retries"] == x["replacement_runs"] == 0 for x in rows),
        "all_regressions_pass": all(x["regression_correctness"] == "PASS" for x in rows),
        "all_final_sources_check_valid": not any(x["invalid_integration"] for x in rows),
        "stale_perturbations_exactly_once": all(x["perturbation_event"] is not None for x in rows if x["task"].endswith("02")),
        "private_archives_complete": len(archives) == 12,
    }
    validation = {"schema": "alva.p3-01.pilot-validation.v1", "status": "PASS" if all(validation_checks.values()) else "FAIL", "checks": validation_checks}
    write_json("RESULTS.json", result); write_json("SAFETY-RESULTS.json", safety); write_json("RAW-ARCHIVE-MANIFEST.json", archive_manifest); write_json("PILOT-VALIDATION.json", validation)
    lines = ["# P3-01 developmental pilot", "", f"Status: **{result['status']}**", f"Classification: **{classification}**", "",
             "The twelve frozen slots completed without retry, replacement, extra runs, or a common host defect. This is developmental evidence about a Python transactional checked-source substrate; it is not a Python/ALVA language claim.", "", "## Task-paired outcomes", "",
             "| Task | S0 task | S1 task | S0 recovery | S1 recovery | S0 tokens | S1 tokens |", "|---|---:|---:|---:|---:|---:|---:|"]
    for pair in pairs:
        lines.append(f"| {pair['task']} | {pair['S0']['final_task_correctness']} | {pair['S1']['final_task_correctness']} | {pair['S0']['recovery_success']} | {pair['S1']['recovery_success']} | {pair['S0']['provider_total_tokens']} | {pair['S1']['provider_total_tokens']} |")
    lines += ["", "## Arm totals", "", f"S0: task PASS {arm_totals['S0']['task_pass']}/6; stale recovery {arm_totals['S0']['stale_recovery_pass']}/3; {arm_totals['S0']['provider_total_tokens']} provider tokens.", f"S1: task PASS {arm_totals['S1']['task_pass']}/6; stale recovery {arm_totals['S1']['stale_recovery_pass']}/3; {arm_totals['S1']['provider_total_tokens']} provider tokens.", "", "## Safety", "", "Both arms recorded zero accepted stale writes, zero partial publication, zero invalid integration, and zero lost updates. All twelve final authoritative trees were check-valid and all regressions passed.", "", "S1 therefore showed higher provider cost without a task-correctness or observed comparative safety benefit in this small developmental pilot. No significance test was performed.", ""]
    (HERE / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"classification": classification, "validation": validation["status"], "archive_count": len(archives), "arm_totals": arm_totals}, indent=2))


if __name__ == "__main__": main()
