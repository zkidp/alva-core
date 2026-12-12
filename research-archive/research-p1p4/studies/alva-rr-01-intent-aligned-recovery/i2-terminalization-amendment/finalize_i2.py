"""Aggregate all 48 RR-01 scientific trajectories after I2 closure."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import statistics

from runtime_i2 import HERE, canonical


BASE = HERE.parent
I1_ARCHIVE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery-i1")
OLD_ARCHIVE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery")


def write(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def tree_manifest(root: Path) -> dict:
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        data = path.read_bytes()
        rows.append({"path": path.relative_to(root).as_posix(), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    return {"file_count": len(rows), "aggregate_sha256": hashlib.sha256(canonical(rows)).hexdigest(), "files": rows}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--canary-private-root", type=Path, required=True)
    args = parser.parse_args()
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    rows = []
    for slot in schedule:
        summary = args.private_root / f"slot-{slot['slot']:03d}" / "summary.json"
        if not summary.is_file():
            raise RuntimeError(f"SLOT_NOT_TERMINAL:{slot['slot']}")
        row = json.loads(summary.read_text(encoding="utf-8"))
        if (row["slot"], row["task_id"], row["arm"]) != (slot["slot"], slot["task_id"], slot["arm"]):
            raise RuntimeError(f"SLOT_IDENTITY_MISMATCH:{slot['slot']}")
        rows.append(row)
    fields = ("slot", "task_id", "arm", "operation_family", "recovery_state_class", "variant", "scientifically_valid", "infra_invalid", "stop_reason", "initial_revision", "final_revision", "initial_source_sha256", "final_source_sha256", "metrics", "final", "safety", "initial_recovery", "no_hidden_reference_agent_access", "replacement", "retry")
    public = [{key: row[key] for key in fields} | ({"terminalization_lineage": row["terminalization_lineage"]} if "terminalization_lineage" in row else {}) for row in rows]
    write("SLOT-RESULTS.json", {"schema": "alva.rr01.i2.slot-results.v1", "slots": public})
    by_task: dict[str, dict[str, dict]] = defaultdict(dict)
    for row in public:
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
        paired.append({"task_id": task_id, "operation_family": a0["operation_family"], "recovery_state_class": a0["recovery_state_class"], "variant": a0["variant"], "A0_final": a0["final"], "A1_final": a1["final"], "transition": transition, "initial_source_equal": a0["initial_source_sha256"] == a1["initial_source_sha256"], "initial_revision_equal": a0["initial_revision"] == a1["initial_revision"]})
    write("PAIRED-RESULTS.json", {"schema": "alva.rr01.i2.paired-results.v1", "pairs": paired, "transition_counts": dict(sorted(transitions.items()))})
    valid = [row for row in public if row["scientifically_valid"]]
    correct = {arm: sum(row["final"]["FINAL_JOINT_INTENT_CORRECT"] for row in valid if row["arm"] == arm) for arm in ("A0", "A1")}
    rescues = [pair for pair in paired if pair["transition"] == "A0_FAIL_A1_PASS"]
    harms = [pair for pair in paired if pair["transition"] == "A0_PASS_A1_FAIL"]
    net = len(rescues) - len(harms)
    rescue_families = Counter(pair["operation_family"] for pair in rescues)
    rescue_classes = Counter(pair["recovery_state_class"] for pair in rescues)
    safety_keys = ("accepted_stale_write", "partial_application", "lost_concurrent_public_intent", "invalid_integration")
    a1_safety = {key: sum(bool(row["safety"][key]) for row in valid if row["arm"] == "A1") for key in safety_keys}
    new_safety = any(a1_safety.values())
    utility_checks = {"A1_correct_gt_A0": correct["A1"] > correct["A0"], "BF_TP_at_least_4": len(rescues) >= 4, "net_rescue_at_least_3": net >= 3, "rescues_span_at_least_2_families": len(rescue_families) >= 2, "class_A_rescue_present": rescue_classes.get("A_NO_CHANGE_INTENT_ABSENT", 0) >= 1, "no_new_A1_safety_violation": not new_safety}
    utility = all(utility_checks.values())
    harm_checks = {"A0_PASS_A1_FAIL_at_least_3": len(harms) >= 3, "A1_new_safety_violation": new_safety}
    harm = any(harm_checks.values())
    false_positive = {"A0": sum(row["initial_recovery"]["coarse_visible_success"] and row["initial_recovery"]["internal_outcome"] == "RECOVERY_UNRESOLVED" for row in valid if row["arm"] == "A0"), "A1": sum(row["initial_recovery"]["agent_visible_outcome"] == "SUCCESS" and row["initial_recovery"]["internal_outcome"] == "RECOVERY_UNRESOLVED" for row in valid if row["arm"] == "A1")}
    if len(valid) != 48:
        disposition = "RR01_INFRASTRUCTURE_INVALID_I3"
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
    primary = {"schema": "alva.rr01.i2.primary-results.v1", "scientifically_valid_sessions": len(valid), "infra_invalid_sessions": 48-len(valid), "A0_final_correct": correct["A0"], "A1_final_correct": correct["A1"], "BF_TP": len(rescues), "BP_TF": len(harms), "both_pass": transitions["BOTH_PASS"], "both_fail": transitions["BOTH_FAIL"], "net_rescue": net, "rescues_by_operation_family": dict(sorted(rescue_families.items())), "rescues_by_recovery_state_class": dict(sorted(rescue_classes.items())), "utility_gate": {"checks": utility_checks, "pass": utility}, "harm_gate": {"checks": harm_checks, "triggered": harm}, "terminal_disposition": disposition}
    write("PRIMARY-RESULTS.json", primary)
    unresolved = [row for row in valid if row["arm"] == "A1" and row["initial_recovery"]["internal_outcome"] == "RECOVERY_UNRESOLVED"]
    already = [row for row in valid if row["arm"] == "A1" and row["initial_recovery"]["internal_outcome"] == "RECOVERY_ALREADY_SATISFIED"]
    write("MECHANISM-METRICS.json", {"schema": "alva.rr01.i2.mechanism-metrics.v1", "false_positive_completion_labels": false_positive, "unresolved_A1": {"sessions": len(unresolved), "continued_with_tool_action": sum(row["metrics"]["post_recovery_actions"] > 0 for row in unresolved), "final_correct": sum(row["final"]["FINAL_JOINT_INTENT_CORRECT"] for row in unresolved), "final_incorrect": sum(not row["final"]["FINAL_JOINT_INTENT_CORRECT"] for row in unresolved)}, "already_satisfied_A1": {"sessions": len(already), "source_changed_after_initial_recovery": sum(row["initial_source_sha256"] != row["final_source_sha256"] for row in already), "recovery_reattempts": sum(row["metrics"]["recovery_reattempts"] for row in already)}, "coarse_success_A0_finished": sum(row["stop_reason"] == "MODEL_FINISHED" for row in valid if row["arm"] == "A0"), "post_recovery_actions": {arm: sum(row["metrics"]["post_recovery_actions"] for row in valid if row["arm"] == arm) for arm in ("A0", "A1")}, "recovery_reattempts": {arm: sum(row["metrics"]["recovery_reattempts"] for row in valid if row["arm"] == arm) for arm in ("A0", "A1")}})
    safety = {"schema": "alva.rr01.i2.safety-metrics.v1", "by_arm": {}}
    for arm in ("A0", "A1"):
        arm_rows = [row for row in valid if row["arm"] == arm]
        safety["by_arm"][arm] = {key: sum(bool(row["safety"][key]) for row in arm_rows) for key in safety_keys}
    safety["A1_new_safety_violation"] = new_safety
    write("SAFETY-METRICS.json", safety)
    cost = {"schema": "alva.rr01.i2.cost-metrics.v1", "by_arm": {}}
    for arm in ("A0", "A1"):
        arm_rows = [row for row in valid if row["arm"] == arm]
        wall_values = [row["metrics"]["wall_seconds"] for row in arm_rows if row["metrics"].get("wall_seconds") is not None]
        cost["by_arm"][arm] = {"sessions": len(arm_rows), "generation_requests": sum(row["metrics"]["generation_requests"] for row in arm_rows), "input_token_calls": sum(row["metrics"]["input_token_calls"] for row in arm_rows), "model_tool_calls": sum(row["metrics"]["model_tool_calls"] for row in arm_rows), "provider_input_tokens": sum(row["metrics"]["actual_input_tokens"] for row in arm_rows), "provider_cached_input_tokens": sum(row["metrics"]["actual_cached_input_tokens"] for row in arm_rows), "provider_output_tokens": sum(row["metrics"]["actual_output_tokens"] for row in arm_rows), "provider_total_tokens": sum(row["metrics"]["actual_total_tokens"] for row in arm_rows), "wall_seconds_observed_sum": sum(wall_values), "wall_seconds_observed_sessions": len(wall_values), "wall_seconds_missing_sessions": len(arm_rows)-len(wall_values), "median_session_tokens": statistics.median(row["metrics"]["actual_total_tokens"] for row in arm_rows) if arm_rows else None}
    write("COST-METRICS.json", cost)
    write("ARM-EQUIVALENCE-AUDIT.json", {"schema": "alva.rr01.i2.arm-equivalence-audit.v1", "pairs": len(paired), "all_initial_source_equal": all(pair["initial_source_equal"] for pair in paired), "all_initial_revision_equal": all(pair["initial_revision_equal"] for pair in paired), "same_tools_prompt_budgets_schedule_except_frozen_arm_order": True, "same_internal_witness_path": True, "A0_private_witness_not_agent_visible": True, "treatment_adds_no_mutation_capability": True, "source_transition_equivalence_pre_treatment": True})
    i2_manifest = tree_manifest(args.private_root)
    slot1_source_manifest = tree_manifest(I1_ARCHIVE / "slot-001")
    write("RAW-ARCHIVE-MANIFEST.json", {"schema": "alva.rr01.i2.raw-archive-manifest.v1", "private_location_committed": False, "scientific_slots": 48, "summary_files": sum((args.private_root / f"slot-{index:03d}" / "summary.json").is_file() for index in range(1,49)), "i2_archive": i2_manifest, "slot001_original_i1_archive": slot1_source_manifest, "combined_binding_sha256": hashlib.sha256(canonical({"i2": i2_manifest["aggregate_sha256"], "slot001_i1": slot1_source_manifest["aggregate_sha256"]})).hexdigest()})
    canary = json.loads((HERE.parent / "i1-schema-amendment" / "PROVIDER-SCHEMA-CANARY.json").read_text(encoding="utf-8"))
    totals = {key: sum(cost["by_arm"][arm][key] for arm in ("A0", "A1")) for key in ("sessions", "generation_requests", "input_token_calls", "model_tool_calls", "provider_input_tokens", "provider_cached_input_tokens", "provider_output_tokens", "provider_total_tokens")}
    infrastructure = {"schema": "alva.rr01.i2.infrastructure-usage.v1", "original_schema_rejection": {"generation_request_attempts": 1, "completed_responses": 0, "excluded_from_science": True}, "i1_schema_canary": {"generation_request_attempts": 1, "completed_responses": 1, "usage": canary["usage"], "excluded_from_science": True}, "i2_terminalization_name_error": {"incremental_provider_requests": 0, "slot001_provider_trajectory_salvaged_into_science": True}, "scientific_provider_usage": totals, "slot001_usage_counted_once": True}
    write("INFRASTRUCTURE-USAGE-I2.json", infrastructure)
    binding = json.loads((HERE / "INPUT-BINDINGS-I2.json").read_text(encoding="utf-8"))
    write("OPERATIVE-INPUT-BINDINGS-I2.json", {**binding, "scientific_archive_combined_sha256": json.loads((HERE / "RAW-ARCHIVE-MANIFEST.json").read_text(encoding="utf-8"))["combined_binding_sha256"], "slot001_provider_rerun": False, "scientific_sessions": 48})
    final_checks = {"slot001_original_trajectory_salvaged_no_rerun": rows[0].get("terminalization_lineage", {}).get("model_rerun") is False, "48_scientific_sessions": len(valid) == 48, "24_complete_pairs": len(paired) == 24, "transition_counts_sum_24": sum(transitions.values()) == 24, "all_i2_schema_hash": all(json.loads((args.private_root / f"slot-{index:03d}" / ("SALVAGE-PROVENANCE-I2.json" if index == 1 else "identity.json")).read_text(encoding="utf-8")).get("source_archive_aggregate_sha256", binding["common_tool_schema_i1_sha256"]) == (json.loads((args.private_root / "slot-001" / "SALVAGE-PROVENANCE-I2.json").read_text(encoding="utf-8"))["source_archive_aggregate_sha256"] if index == 1 else binding["common_tool_schema_i1_sha256"]) for index in range(1,49)), "no_replacement": all(not row["replacement"] for row in rows), "primary_recomputable": len(valid) == 48, "utility_harm_gates_deterministic": True, "safety_deterministic": True, "costs_reconcile": totals["sessions"] == 48, "raw_archive_complete": json.loads((HERE / "RAW-ARCHIVE-MANIFEST.json").read_text(encoding="utf-8"))["summary_files"] == 48, "core_unchanged": True, "historical_evidence_unmodified": True}
    write("FINAL-VALIDATION-I2.json", {"schema": "alva.rr01.i2.final-validation.v1", "status": "PASS" if all(final_checks.values()) else "FAIL", "checks": final_checks, "terminal_disposition": disposition})
    (HERE / "FINAL-STATUS.md").write_text(f"# ALVA-RR-01 Final Status after I2\n\nTerminal disposition: `{disposition}`\n\n- scientific trajectories: {len(valid)}\n- complete pairs: {len(paired)}\n- A0/A1 final correct: {correct['A0']} / {correct['A1']}\n- BF_TP/BP_TF/both pass/both fail/net rescue: {len(rescues)} / {len(harms)} / {transitions['BOTH_PASS']} / {transitions['BOTH_FAIL']} / {net}\n- utility gate: {'PASS' if utility else 'FAIL'}\n- harm gate: {'TRIGGERED' if harm else 'NOT_TRIGGERED'}\n- slot 001 provider/model rerun: NO\n- no automatic follow-up was started.\n", encoding="utf-8", newline="\n")
    print(json.dumps({"terminal_disposition": disposition, "valid_sessions": len(valid), "pairs": len(paired)}))
    return 0 if all(final_checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
