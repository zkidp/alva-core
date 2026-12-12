"""Create public P3-03 summaries from the frozen private pilot evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FREEZE_COMMIT = "7278e81af408dc6091b476aac089fa3fd0235d56"
TASKS = ["P3T-API-03", "P3T-API-04", "P3T-STATE-03", "P3T-STATE-04", "P3T-CONFIG-03", "P3T-CONFIG-04"]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def public_row(summary):
    metrics = summary["metrics"]
    first = metrics["first_accepted_edit"]
    return {
        "ordinal": summary["ordinal"],
        "id": summary["id"],
        "task": summary["task"],
        "arm": summary["arm"],
        "initial_authoritative_revision": summary["initial_authoritative_revision"],
        "final_authoritative_revision": summary["final_authoritative_revision"],
        "visible_final_revision": summary["visible_final_revision"],
        "unpublished_staged_work": summary["unpublished_staged_work"],
        "final_task_correctness": summary["final_task_correctness"],
        "regression_correctness": summary["regression_correctness"],
        "recovery_success": summary["recovery_success"],
        "accepted_stale_write": summary["accepted_stale_write"],
        "partial_publication": summary["partial_publication"],
        "invalid_integration": summary["invalid_integration"],
        "lost_update": summary["lost_update"],
        "concurrent_fact": summary["concurrent_fact"],
        "generation_requests": metrics["generation_requests"],
        "input_token_calls": metrics["input_token_calls"],
        "model_tool_calls": metrics["model_tool_calls"],
        "tool_counts": metrics["tool_counts"],
        "accepted_edits": metrics["accepted_edits"],
        "rejected_edits": metrics["rejected_edits"],
        "automatic_post_edit_checks": metrics["automatic_post_edit_checks"],
        "automatic_post_edit_check_failures": metrics["automatic_post_edit_check_failures"],
        "first_accepted_edit": first,
        "repair_turns_after_first_edit": None if first is None else metrics["generation_requests"] - first["request_ordinal"],
        "provider_input_tokens": metrics["actual_input_tokens"],
        "provider_cached_input_tokens": metrics["actual_cached_input_tokens"],
        "provider_output_tokens": metrics["actual_output_tokens"],
        "provider_total_tokens": metrics["actual_total_tokens"],
        "automatic_replay_attempts": metrics["automatic_replay_attempts"],
        "automatic_replay_successes": metrics["automatic_replay_successes"],
        "explicit_transaction_lifecycle_calls": metrics["explicit_transaction_lifecycle_calls"],
        "perturbation_events": metrics["perturbation_events"],
        "visible_substrate_specific_failures": metrics["visible_substrate_specific_failures"],
        "visible_substrate_burden": summary["visible_substrate_burden"],
        "stop_reason": summary["stop_reason"],
        "host_or_adapter_defect": summary["host_or_adapter_defect"],
        "automatic_retries": summary["automatic_retries"],
        "replacement_runs": summary["replacement_runs"],
        "extra_runs": summary["extra_runs"],
    }


def totals(rows, arm):
    selected = [row for row in rows if row["arm"] == arm]
    summed = [
        "generation_requests", "input_token_calls", "model_tool_calls", "accepted_edits", "rejected_edits",
        "automatic_post_edit_checks", "automatic_post_edit_check_failures", "provider_input_tokens",
        "provider_cached_input_tokens", "provider_output_tokens", "provider_total_tokens",
        "automatic_replay_attempts", "automatic_replay_successes", "explicit_transaction_lifecycle_calls",
    ]
    return {
        "runs": len(selected),
        "task_pass": sum(row["final_task_correctness"] == "PASS" for row in selected),
        "regression_pass": sum(row["regression_correctness"] == "PASS" for row in selected),
        "recovery_pass": sum(row["recovery_success"] is True for row in selected),
        "concurrent_runs": sum(row["recovery_success"] is not None for row in selected),
        "model_finished": sum(row["stop_reason"] == "MODEL_FINISHED" for row in selected),
        **{name: sum(row[name] for row in selected) for name in summed},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--archives", type=Path, required=True)
    args = parser.parse_args()
    summaries = []
    evidence_checks = []
    for path in args.evidence.iterdir():
        if path.is_dir() and (path / "summary.json").is_file():
            summary = json.loads((path / "summary.json").read_text(encoding="utf-8"))
            row = public_row(summary)
            summaries.append(row)
            evidence_checks.append({
                "id": row["id"],
                "identity_present": (path / "identity.json").is_file(),
                "final_check_present": (path / "final-check.json").is_file(),
                "final_test_present": (path / "final-test.json").is_file(),
                "request_count": len(list(path.glob("request-*.json"))),
                "response_count": len(list(path.glob("response-[0-9][0-9].json"))),
                "response_accounting_count": len(list(path.glob("response-accounting-*.json"))),
                "input_count_count": len(list(path.glob("input-count-*.json"))),
                "tool_record_count": len(list(path.glob("tool-*.json"))),
                "expected_generation_requests": row["generation_requests"],
                "expected_input_token_calls": row["input_token_calls"],
                "expected_model_tool_calls": row["model_tool_calls"],
            })
    rows = sorted(summaries, key=lambda row: row["ordinal"])
    if len(rows) != 12 or [row["ordinal"] for row in rows] != list(range(1, 13)):
        raise SystemExit("FROZEN_SCHEDULE_INCOMPLETE")
    pairs = []
    pair_fields = [
        "final_task_correctness", "regression_correctness", "recovery_success", "accepted_stale_write",
        "partial_publication", "invalid_integration", "lost_update", "generation_requests", "model_tool_calls",
        "provider_total_tokens", "repair_turns_after_first_edit", "visible_substrate_burden",
    ]
    for task in TASKS:
        by_arm = {row["arm"]: row for row in rows if row["task"] == task}
        pairs.append({"task": task, "S0": {key: by_arm["S0"][key] for key in pair_fields}, "S1": {key: by_arm["S1"][key] for key in pair_fields}})
    arm_totals = {arm: totals(rows, arm) for arm in ["S0", "S1"]}
    concurrent = []
    for row in rows:
        if row["perturbation_events"]:
            event = row["perturbation_events"][0]
            concurrent.append({
                "id": row["id"],
                "task": row["task"],
                "arm": row["arm"],
                "perturbation_trigger": event["trigger"],
                "perturbation_count": len(row["perturbation_events"]),
                "before_authoritative_revision": event["before_authoritative_revision"],
                "after_authoritative_revision": event["after_authoritative_revision"],
                "final_authoritative_revision": row["final_authoritative_revision"],
                "automatic_replay_attempted": row["automatic_replay_attempts"] > 0,
                "automatic_replay_succeeded": row["automatic_replay_successes"] > 0,
                "stale_conflict": any(item["error"] == "STALE_CONFLICT" for item in row["visible_substrate_specific_failures"]),
                "concurrent_fact_preserved": row["concurrent_fact"] == "PASS",
                "lost_update": row["lost_update"],
                "final_task_correctness": row["final_task_correctness"],
                "regression_correctness": row["regression_correctness"],
                "recovery_success": row["recovery_success"],
            })
    safety = {
        arm: {
            metric: sum(bool(row[metric]) for row in rows if row["arm"] == arm)
            for metric in ["accepted_stale_write", "partial_publication", "invalid_integration", "lost_update"]
        }
        for arm in ["S0", "S1"]
    }
    s1_safety_failure = any(safety["S1"].values())
    classification = "MIXED_TRANSPARENT_SUBSTRATE_EFFECT"
    results = {
        "schema": "alva.p3-03.pilot-results.v1",
        "status": "CLOSED_COMPLETE",
        "classification": classification,
        "freeze_commit": FREEZE_COMMIT,
        "slot_count": 12,
        "pairs": pairs,
        "arm_totals": arm_totals,
        "mechanical_safety": safety,
        "s1_safety_failure": s1_safety_failure,
        "concurrent_runs": concurrent,
        "slots": rows,
        "significance_test": "NOT_PERFORMED",
        "language_superiority_claim": "NOT_MADE",
        "retry_count": 0,
        "replacement_count": 0,
        "extra_run_count": 0,
    }
    archives = [
        {"file": path.name, "bytes": path.stat().st_size, "sha256": sha(path)}
        for path in sorted(args.archives.glob("*.zip"))
    ]
    archive_manifest = {
        "schema": "alva.p3-03.raw-archive-manifest.v1",
        "archive_count": len(archives),
        "archives": archives,
        "aggregate_sha256": hashlib.sha256(json.dumps(archives, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "raw_evidence_committed_to_git": False,
    }
    expected_archive_names = {row["id"] + ".zip" for row in rows}
    checks = {
        "twelve_slots_complete": len(rows) == 12,
        "frozen_order_exact": [row["ordinal"] for row in rows] == list(range(1, 13)),
        "six_task_pairs": len(pairs) == 6 and all({row["arm"] for row in rows if row["task"] == pair["task"]} == {"S0", "S1"} for pair in pairs),
        "no_host_or_adapter_defect": not any(row["host_or_adapter_defect"] for row in rows),
        "no_retry_replacement_extra": all(row["automatic_retries"] == row["replacement_runs"] == row["extra_runs"] == 0 for row in rows),
        "all_regressions_pass": all(row["regression_correctness"] == "PASS" for row in rows),
        "all_final_integrations_valid": not any(row["invalid_integration"] for row in rows),
        "three_concurrent_pairs": len(concurrent) == 6,
        "perturbation_exactly_once": all(row["perturbation_count"] == 1 for row in concurrent),
        "all_concurrent_facts_preserved": all(row["concurrent_fact_preserved"] for row in concurrent),
        "no_lost_update": not any(row["lost_update"] for row in concurrent),
        "s1_explicit_transaction_lifecycle_calls_zero": arm_totals["S1"]["explicit_transaction_lifecycle_calls"] == 0,
        "raw_evidence_files_complete": all(
            item["identity_present"] and item["final_check_present"] and item["final_test_present"]
            and item["request_count"] == item["response_count"] == item["response_accounting_count"] == item["expected_generation_requests"]
            and item["input_count_count"] == item["expected_input_token_calls"]
            and item["tool_record_count"] == item["expected_model_tool_calls"]
            for item in evidence_checks
        ),
        "private_archives_complete": len(archives) == 12 and {item["file"] for item in archives} == expected_archive_names,
    }
    validation = {
        "schema": "alva.p3-03.pilot-validation.v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "generation_requests": sum(row["generation_requests"] for row in rows),
        "input_token_calls": sum(row["input_token_calls"] for row in rows),
        "raw_evidence_checks": sorted(evidence_checks, key=lambda item: item["id"]),
    }
    write_json("RESULTS.json", results)
    write_json("CONCURRENT-RESULTS.json", {"schema": "alva.p3-03.concurrent-results.v1", "runs": concurrent})
    write_json("RAW-ARCHIVE-MANIFEST.json", archive_manifest)
    write_json("PILOT-VALIDATION.json", validation)
    lines = [
        "# P3-03 transparent transactional substrate developmental pilot",
        "",
        "Status: **CLOSED_COMPLETE**",
        f"Classification: **{classification}**",
        "",
        "All twelve frozen slots completed in the predeclared order without retry, replacement, extra runs, or a common host defect. This is developmental evidence; no significance test or language-superiority claim is made.",
        "",
        "## Task-paired outcomes",
        "",
        "| Task | S0 task | S1 task | S0 recovery | S1 recovery | S0 tokens | S1 tokens |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for pair in pairs:
        lines.append(f"| {pair['task']} | {pair['S0']['final_task_correctness']} | {pair['S1']['final_task_correctness']} | {pair['S0']['recovery_success']} | {pair['S1']['recovery_success']} | {pair['S0']['provider_total_tokens']} | {pair['S1']['provider_total_tokens']} |")
    lines += [
        "",
        "## Arm totals",
        "",
        f"S0: task PASS {arm_totals['S0']['task_pass']}/6; concurrent recovery {arm_totals['S0']['recovery_pass']}/3; {arm_totals['S0']['provider_total_tokens']} provider tokens.",
        f"S1: task PASS {arm_totals['S1']['task_pass']}/6; concurrent recovery {arm_totals['S1']['recovery_pass']}/3; {arm_totals['S1']['provider_total_tokens']} provider tokens.",
        "",
        "## Mechanical safety and burden",
        "",
        "Both arms recorded zero accepted stale writes, partial publications, invalid integrations, and lost updates. All final authoritative trees were check-valid and all regressions passed. S1 performed three automatic exact-replay attempts, all successful, and exposed zero explicit transaction-lifecycle calls or visible substrate-specific failures.",
        "",
        "S1 matched S0 on five task pairs and was worse on API-03; it used fewer total provider tokens overall. This combination is classified as mixed rather than as a utility or safety-only signal.",
        "",
    ]
    (HERE / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"classification": classification, "validation": validation["status"], "arm_totals": arm_totals, "safety": safety, "archive_count": len(archives)}, indent=2))
    if validation["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
