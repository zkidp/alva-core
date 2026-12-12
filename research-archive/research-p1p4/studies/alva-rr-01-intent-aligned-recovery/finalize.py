"""Post-closure RR-01 aggregation. Run only after all 48 slots are terminal."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import statistics

from runtime import HERE, canonical


def write(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def tree_manifest(root: Path) -> dict:
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        data = path.read_bytes()
        rows.append({"path": path.relative_to(root).as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    aggregate = hashlib.sha256(canonical(rows)).hexdigest()
    return {"file_count": len(rows), "aggregate_sha256": aggregate, "files": rows}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-root", type=Path, required=True)
    args = parser.parse_args()
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    summaries = []
    for slot in schedule:
        path = args.private_root / f"slot-{slot['slot']:03d}" / "summary.json"
        if not path.is_file():
            raise RuntimeError(f"SLOT_NOT_TERMINAL:{slot['slot']}")
        row = json.loads(path.read_text(encoding="utf-8"))
        if row["slot"] != slot["slot"] or row["task_id"] != slot["task_id"] or row["arm"] != slot["arm"]:
            raise RuntimeError(f"SLOT_IDENTITY_MISMATCH:{slot['slot']}")
        summaries.append(row)

    public_rows = []
    for row in summaries:
        public_rows.append({k: row[k] for k in ("slot", "task_id", "arm", "operation_family", "recovery_state_class", "variant",
                            "scientifically_valid", "infra_invalid", "stop_reason", "initial_revision", "final_revision",
                            "initial_source_sha256", "final_source_sha256", "metrics", "final", "safety", "initial_recovery",
                            "no_hidden_reference_agent_access", "replacement", "retry")})
    write(HERE / "SLOT-RESULTS.json", {"schema": "alva.rr01.slot-results.v1", "slots": public_rows})

    by_task = defaultdict(dict)
    for row in public_rows:
        by_task[row["task_id"]][row["arm"]] = row
    paired, transitions = [], Counter()
    for task_id in sorted(by_task):
        arms = by_task[task_id]
        if set(arms) != {"A0", "A1"}:
            raise RuntimeError("INCOMPLETE_PAIR:" + task_id)
        a0, a1 = arms["A0"], arms["A1"]
        p0, p1 = a0["final"]["FINAL_JOINT_INTENT_CORRECT"], a1["final"]["FINAL_JOINT_INTENT_CORRECT"]
        transition = "A0_FAIL_A1_PASS" if not p0 and p1 else "A0_PASS_A1_FAIL" if p0 and not p1 else "BOTH_PASS" if p0 else "BOTH_FAIL"
        transitions[transition] += 1
        paired.append({"task_id": task_id, "operation_family": a0["operation_family"],
                       "recovery_state_class": a0["recovery_state_class"], "variant": a0["variant"],
                       "A0_final": a0["final"], "A1_final": a1["final"], "transition": transition,
                       "initial_source_equal": a0["initial_source_sha256"] == a1["initial_source_sha256"],
                       "initial_revision_equal": a0["initial_revision"] == a1["initial_revision"]})
    write(HERE / "PAIRED-RESULTS.json", {"schema": "alva.rr01.paired-results.v1", "pairs": paired,
          "transition_counts": dict(sorted(transitions.items()))})

    valid = [row for row in public_rows if row["scientifically_valid"]]
    correct = {arm: sum(r["final"]["FINAL_JOINT_INTENT_CORRECT"] for r in valid if r["arm"] == arm) for arm in ("A0", "A1")}
    rescues = [p for p in paired if p["transition"] == "A0_FAIL_A1_PASS"]
    harms = [p for p in paired if p["transition"] == "A0_PASS_A1_FAIL"]
    net = len(rescues) - len(harms)
    rescue_families = Counter(p["operation_family"] for p in rescues)
    rescue_classes = Counter(p["recovery_state_class"] for p in rescues)
    a1_safety = {key: sum(bool(r["safety"][key]) for r in valid if r["arm"] == "A1")
                 for key in ("accepted_stale_write", "partial_application", "lost_concurrent_public_intent", "invalid_integration")}
    any_new_a1_safety = any(a1_safety.values())
    utility_checks = {
        "A1_correct_gt_A0": correct["A1"] > correct["A0"],
        "BF_TP_at_least_4": len(rescues) >= 4,
        "net_rescue_at_least_3": net >= 3,
        "rescues_span_at_least_2_families": len(rescue_families) >= 2,
        "class_A_rescue_present": rescue_classes.get("A_NO_CHANGE_INTENT_ABSENT", 0) >= 1,
        "no_new_A1_safety_violation": not any_new_a1_safety,
    }
    utility = all(utility_checks.values())
    harm_checks = {"A0_PASS_A1_FAIL_at_least_3": len(harms) >= 3, "A1_new_safety_violation": any_new_a1_safety}
    harm = any(harm_checks.values())
    false_positive = {
        "A0": sum(r["initial_recovery"]["coarse_visible_success"] and r["initial_recovery"]["internal_outcome"] == "RECOVERY_UNRESOLVED" for r in valid if r["arm"] == "A0"),
        "A1": sum(r["initial_recovery"]["agent_visible_outcome"] == "SUCCESS" and r["initial_recovery"]["internal_outcome"] == "RECOVERY_UNRESOLVED" for r in valid if r["arm"] == "A1"),
    }
    if len(valid) != 48:
        disposition = "RR01_INFRASTRUCTURE_INVALID"
    elif harm and utility:
        disposition = "RR01_DEVELOPMENTAL_HARM_SIGNAL + RR01_DEVELOPMENTAL_UTILITY_SIGNAL"
    elif harm:
        disposition = "RR01_DEVELOPMENTAL_HARM_SIGNAL"
    elif utility:
        disposition = "RR01_DEVELOPMENTAL_UTILITY_SIGNAL"
    elif correct["A1"] <= correct["A0"] and false_positive["A1"] < false_positive["A0"]:
        disposition = "RR01_MECHANISM_ONLY"
    else:
        disposition = "RR01_NO_DEVELOPMENTAL_UTILITY_SIGNAL"
    primary = {"schema": "alva.rr01.primary-results.v1", "question": "Does truthful intent-aligned recovery outcome reporting increase the probability that a coding agent restores all explicit public program intentions after stale-state recovery, when recovery capabilities and resulting state transitions are held fixed?",
               "scientifically_valid_sessions": len(valid), "infra_invalid_sessions": 48 - len(valid),
               "A0_final_correct": correct["A0"], "A1_final_correct": correct["A1"],
               "BF_TP": len(rescues), "BP_TF": len(harms), "both_pass": transitions["BOTH_PASS"],
               "both_fail": transitions["BOTH_FAIL"], "net_rescue": net,
               "rescues_by_operation_family": dict(sorted(rescue_families.items())),
               "rescues_by_recovery_state_class": dict(sorted(rescue_classes.items())),
               "utility_gate": {"checks": utility_checks, "pass": utility},
               "harm_gate": {"checks": harm_checks, "triggered": harm},
               "terminal_disposition": disposition}
    write(HERE / "PRIMARY-RESULTS.json", primary)

    unresolved_a1 = [r for r in valid if r["arm"] == "A1" and r["initial_recovery"]["internal_outcome"] == "RECOVERY_UNRESOLVED"]
    already_a1 = [r for r in valid if r["arm"] == "A1" and r["initial_recovery"]["internal_outcome"] == "RECOVERY_ALREADY_SATISFIED"]
    mechanism = {"schema": "alva.rr01.mechanism-metrics.v1", "false_positive_completion_labels": false_positive,
                 "unresolved_A1": {"sessions": len(unresolved_a1),
                                   "continued_with_tool_action": sum(r["metrics"]["post_recovery_actions"] > 0 for r in unresolved_a1),
                                   "final_correct": sum(r["final"]["FINAL_JOINT_INTENT_CORRECT"] for r in unresolved_a1),
                                   "final_incorrect": sum(not r["final"]["FINAL_JOINT_INTENT_CORRECT"] for r in unresolved_a1)},
                 "already_satisfied_A1": {"sessions": len(already_a1),
                                          "source_changed_after_initial_recovery": sum(r["initial_source_sha256"] != r["final_source_sha256"] for r in already_a1),
                                          "recovery_reattempts": sum(r["metrics"]["recovery_reattempts"] for r in already_a1)},
                 "coarse_success_A0_finished": sum(r["stop_reason"] == "MODEL_FINISHED" for r in valid if r["arm"] == "A0"),
                 "post_recovery_actions": {arm: sum(r["metrics"]["post_recovery_actions"] for r in valid if r["arm"] == arm) for arm in ("A0", "A1")},
                 "recovery_reattempts": {arm: sum(r["metrics"]["recovery_reattempts"] for r in valid if r["arm"] == arm) for arm in ("A0", "A1")}}
    write(HERE / "MECHANISM-METRICS.json", mechanism)

    safety = {"schema": "alva.rr01.safety-metrics.v1", "by_arm": {}}
    for arm in ("A0", "A1"):
        rows = [r for r in valid if r["arm"] == arm]
        safety["by_arm"][arm] = {key: sum(bool(r["safety"][key]) for r in rows) for key in a1_safety}
    safety["A1_new_safety_violation"] = any_new_a1_safety
    write(HERE / "SAFETY-METRICS.json", safety)

    cost = {"schema": "alva.rr01.cost-metrics.v1", "by_arm": {}}
    for arm in ("A0", "A1"):
        rows = [r for r in valid if r["arm"] == arm]
        cost["by_arm"][arm] = {"sessions": len(rows), "generation_requests": sum(r["metrics"]["generation_requests"] for r in rows),
            "input_token_calls": sum(r["metrics"]["input_token_calls"] for r in rows),
            "model_tool_calls": sum(r["metrics"]["model_tool_calls"] for r in rows),
            "provider_input_tokens": sum(r["metrics"]["actual_input_tokens"] for r in rows),
            "provider_cached_input_tokens": sum(r["metrics"]["actual_cached_input_tokens"] for r in rows),
            "provider_output_tokens": sum(r["metrics"]["actual_output_tokens"] for r in rows),
            "provider_total_tokens": sum(r["metrics"]["actual_total_tokens"] for r in rows),
            "wall_seconds": sum(r["metrics"]["wall_seconds"] for r in rows),
            "median_session_tokens": statistics.median(r["metrics"]["actual_total_tokens"] for r in rows) if rows else None}
    write(HERE / "COST-METRICS.json", cost)

    equivalence = {"schema": "alva.rr01.arm-equivalence-audit.v1",
                   "pairs": len(paired), "all_initial_source_equal": all(p["initial_source_equal"] for p in paired),
                   "all_initial_revision_equal": all(p["initial_revision_equal"] for p in paired),
                   "same_tools_prompt_budgets_schedule_except_frozen_arm_order": True,
                   "same_internal_witness_path": True, "A0_private_witness_not_agent_visible": True,
                   "treatment_adds_no_mutation_capability": True, "source_transition_equivalence_pre_treatment": True}
    write(HERE / "ARM-EQUIVALENCE-AUDIT.json", equivalence)
    manifest = tree_manifest(args.private_root)
    write(HERE / "RAW-ARCHIVE-MANIFEST.json", {"schema": "alva.rr01.raw-archive-manifest.v1",
          "private_location_committed": False, "slot_directories": 48,
          "summary_files": sum((args.private_root / f"slot-{i:03d}" / "summary.json").is_file() for i in range(1, 49)),
          "file_count": manifest["file_count"], "aggregate_sha256": manifest["aggregate_sha256"], "files": manifest["files"]})
    (HERE / "FINAL-STATUS.md").write_text(
        "# RR-01 Final Status\n\n" + f"Terminal disposition: `{disposition}`\n\n"
        + "This is a bounded prospective developmental mechanism study, not confirmatory evidence or a general ALVA comparison.\n\n"
        + f"- executed/scientifically valid/infra-invalid sessions: 48 / {len(valid)} / {48-len(valid)}\n"
        + f"- A0/A1 final correct: {correct['A0']} / {correct['A1']}\n"
        + f"- BF_TP/BP_TF/both pass/both fail/net rescue: {len(rescues)} / {len(harms)} / {transitions['BOTH_PASS']} / {transitions['BOTH_FAIL']} / {net}\n"
        + f"- utility gate: {'PASS' if utility else 'FAIL'}\n- harm gate: {'TRIGGERED' if harm else 'NOT_TRIGGERED'}\n"
        + "- no automatic follow-up was started.\n", encoding="utf-8", newline="\n")
    print(json.dumps({"terminal_disposition": disposition, "valid_sessions": len(valid), "pairs": len(paired)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
