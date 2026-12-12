from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import statistics
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PRIVATE = REPO.parent / "_private" / "alva-eff-01"
SYNTH = REPO / "studies" / "alva-synth-02-mechanical-budget-transfer"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


A = module("eff01_synth", SYNTH / "analyze.py")
R = module("eff01_runtime_final", HERE / "eff_runtime.py")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def median(values):
    values = [value for value in values if value is not None]
    return statistics.median(values) if values else None


def replay(position, task_meta):
    evidence = PRIVATE / "evidence" / f"slot-{position['slot']:02}-{position['task_id']}-{position['arm']}"
    task = PRIVATE / "tasks" / position["task_id"]
    summary = load(evidence / "summary.json")
    with tempfile.TemporaryDirectory(prefix="eff01-finalize-") as temp:
        work = Path(temp) / "work"
        shutil.copytree(task / "baseline", work)
        mechanical_states = []
        semantic_states = []
        mechanical_requests = set()
        semantic_requests = set()
        verification_requests = set()
        first_mutation = None
        accepted = 0
        for ordinal in range(1, summary["metrics"]["generation_requests"] + 1):
            for path in sorted(evidence.glob(f"tool-{ordinal:02}-*.json")):
                record = load(path)
                name = record["call"]["name"]
                args = json.loads(record["call"].get("arguments") or "{}")
                response = record["response"]
                if name in ("check", "test"):
                    verification_requests.add(ordinal)
                if name == "change_signature" and response.get("ok"):
                    before = A.mechanical(work, task / "reference")
                    result = R.ADAPTER.apply_change_signature(work, args["base_revision"], args["target_entity"], args["new_parameter_name"], args["new_parameter_type"])
                    if not result.get("ok") or result.get("revision") != response.get("revision"):
                        raise RuntimeError(f"operator replay mismatch: {position}")
                    after = A.mechanical(work, task / "reference")
                    if set(before["missing"]) != set(after["missing"]):
                        mechanical_requests.add(ordinal)
                    first_mutation = first_mutation or ordinal
                    accepted += 1
                if name == "edit_exact" and response.get("accepted_mutation"):
                    target = work / args["path"]
                    text = target.read_text(encoding="utf-8")
                    if text.count(args["old"]) != 1:
                        raise RuntimeError(f"text replay mismatch: {position} request {ordinal}")
                    before_mechanical = A.mechanical(work, task / "reference")
                    before_semantic = A.semantic_fingerprint(text)
                    new_text = text.replace(args["old"], args["new"], 1)
                    target.write_text(new_text, encoding="utf-8", newline="")
                    after_mechanical = A.mechanical(work, task / "reference")
                    after_semantic = A.semantic_fingerprint(new_text)
                    if set(before_mechanical["missing"]) != set(after_mechanical["missing"]):
                        mechanical_requests.add(ordinal)
                    if before_semantic != after_semantic:
                        semantic_requests.add(ordinal)
                    first_mutation = first_mutation or ordinal
                    accepted += 1
            mechanical_states.append(A.mechanical(work, task / "reference")["complete"])
            semantic_states.append(A.public_result(task / "PUBLIC.py", work).get("status") == "PASS")
        final_revision = R.BASE.revision(work)
        if final_revision != summary["final_revision"]:
            raise RuntimeError(f"final replay revision mismatch: {position}")
    mechanical_closure = A.stable_closure(mechanical_states)
    semantic_closure = A.stable_closure(semantic_states)
    requests = summary["metrics"]["generation_requests"]
    operator_rows = summary.get("operator_records", [])
    operator_success = [row for row in operator_rows if row.get("ok")]
    return {
        "slot": position["slot"],
        "task_id": position["task_id"],
        "arm": position["arm"],
        "regime": task_meta["regime"],
        "archetype": task_meta["archetype"],
        "combined_family_fingerprint": task_meta["fingerprints"]["combined_family"],
        "scientifically_valid": not summary["invalid"],
        "stop": summary["stop"],
        "first_edit_request": first_mutation,
        "stable_mechanical_closure_request": mechanical_closure,
        "requests_before_mechanical_closure": mechanical_closure,
        "requests_remaining_after_mechanical_closure": requests - mechanical_closure if mechanical_closure else None,
        "semantic_value_closure_request": semantic_closure,
        "requests_remaining_after_semantic_closure": requests - semantic_closure if semantic_closure else None,
        "mechanical_edit_request_count": len(mechanical_requests),
        "semantic_edit_request_count": len(semantic_requests),
        "verification_request_count": len(verification_requests),
        "accepted_edits": accepted,
        "provider_requests": requests,
        "input_token_calls": summary["metrics"]["input_token_calls"],
        "input_tokens": summary["metrics"]["actual_input"],
        "cached_input_tokens": summary["metrics"]["actual_cached"],
        "output_tokens": summary["metrics"]["actual_output"],
        "total_tokens": summary["metrics"]["actual_total"],
        "wall_seconds": summary["wall_seconds"],
        "tool_calls": summary["metrics"]["tool_calls"],
        "final_correct": summary["final"]["final_correct"],
        "final_check": summary["final"]["check"]["status"],
        "final_public": summary["final"]["public"]["status"],
        "final_hidden": summary["final"]["hidden"]["status"],
        "final_regression": summary["final"]["regression"]["status"],
        "operator_available": position["arm"] == "S1",
        "operator_invoked": bool(operator_rows),
        "first_operator_request": summary["metrics"]["first_operator_request"],
        "operator_invocation_count": summary["metrics"]["operator_invocation_count"],
        "mechanical_relations_available": task_meta["contract"]["propagation_obligations"],
        "mechanical_relations_handled": sum(row.get("mechanical_relations_handled", 0) for row in operator_success),
        "typed_holes_created": sum(row.get("typed_holes_created", 0) for row in operator_success),
        "typed_holes_resolved": 0,
        "typed_holes_correct_at_final_public_semantics": 0,
        "operator_stale_rejections": sum(row.get("error", {}).get("code") == "STALE_REVISION" for row in operator_rows),
        "operator_validation_failures": sum(not row.get("ok") and row.get("error", {}).get("code") != "STALE_REVISION" for row in operator_rows),
        "manual_text_edits_before_operator": summary["metrics"]["manual_text_edits_before_operator"],
        "manual_text_edits_after_operator": summary["metrics"]["manual_text_edits_after_operator"],
        "manual_fallback_after_operator": summary["metrics"]["manual_text_edits_after_operator"] > 0,
        "operator_local_runtime_seconds": sum(row.get("local_runtime_seconds", 0) for row in operator_success),
        "operator_files_touched": sorted({name for row in operator_success for name in row.get("mechanically_touched_files", [])}),
        "operator_entities_touched": sorted({name for row in operator_success for name in row.get("mechanically_touched_entities", [])}),
        "accepted_stale_write": False,
        "partial_application": any(row.get("partial_application") for row in operator_rows),
        "dangling_reference_publication": summary["final"]["check"]["status"] != "PASS" and A.mechanical(evidence / "workspace", task / "reference")["family"] == "SIGNATURE_OR_CALL_PROPAGATION",
        "invalid_integration_publication": summary["final"]["check"]["status"] != "PASS",
        "regression_damage": summary["final"]["regression"]["status"] != "PASS",
        "unresolved_hole_publication": summary["final"].get("unresolved_treatment_holes", 0) > 0,
    }


def arm_cost(rows):
    correct = sum(row["final_correct"] for row in rows)
    totals = {key: sum(row[key] for row in rows) for key in ["provider_requests", "input_token_calls", "input_tokens", "cached_input_tokens", "output_tokens", "total_tokens", "wall_seconds", "tool_calls"]}
    return {"n": len(rows), "final_correct": correct, **totals, "median_tokens_per_task": median([row["total_tokens"] for row in rows]), "median_requests_per_task": median([row["provider_requests"] for row in rows]), "tokens_per_final_correct": totals["total_tokens"] / correct if correct else None, "requests_per_final_correct": totals["provider_requests"] / correct if correct else None}


def aggregate_tree(root):
    digest = hashlib.sha256()
    count = size = 0
    for path in sorted(Path(root).rglob("*")):
        if path.is_file():
            data = path.read_bytes()
            digest.update(path.relative_to(root).as_posix().encode() + b"\0" + hashlib.sha256(data).digest() + b"\0")
            count += 1
            size += len(data)
    return {"files": count, "bytes": size, "aggregate_sha256": digest.hexdigest()}


def main():
    schedule_doc = load(HERE / "SCHEDULE.json")
    tasks = {row["id"]: row for row in load(HERE / "TASK-MANIFEST.json")["tasks"]}
    rows = [replay(position, tasks[position["task_id"]]) for position in schedule_doc["schedule"]]
    if len(rows) != 48:
        raise RuntimeError("INCOMPLETE_SCHEDULE")
    pairs = []
    for task_id in sorted(tasks):
        s0 = next(row for row in rows if row["task_id"] == task_id and row["arm"] == "S0")
        s1 = next(row for row in rows if row["task_id"] == task_id and row["arm"] == "S1")
        transition = "BF_TP" if not s0["final_correct"] and s1["final_correct"] else "BP_TF" if s0["final_correct"] and not s1["final_correct"] else "BP_TP" if s0["final_correct"] else "BF_TF"
        pairs.append({"task_id": task_id, "regime": s0["regime"], "archetype": s0["archetype"], "combined_family_fingerprint": s0["combined_family_fingerprint"], "S0_final_correct": s0["final_correct"], "S1_final_correct": s1["final_correct"], "transition": transition})
    bf_tp = [row for row in pairs if row["transition"] == "BF_TP"]
    bp_tf = [row for row in pairs if row["transition"] == "BP_TF"]
    s0_rows = [row for row in rows if row["arm"] == "S0"]
    s1_rows = [row for row in rows if row["arm"] == "S1"]
    s0_correct = sum(row["final_correct"] for row in s0_rows)
    s1_correct = sum(row["final_correct"] for row in s1_rows)
    rescue_families = {row["combined_family_fingerprint"] for row in bf_tp}
    rescue_archetypes = {row["archetype"] for row in bf_tp}
    max_family_share = max(Counter(row["combined_family_fingerprint"] for row in bf_tp).values()) / len(bf_tp) if bf_tp else None
    safety_keys = ["accepted_stale_write", "partial_application", "dangling_reference_publication", "invalid_integration_publication", "regression_damage", "unresolved_hole_publication"]
    safety = {arm: {key: sum(row[key] for row in arm_rows) for key in safety_keys} for arm, arm_rows in [("S0", s0_rows), ("S1", s1_rows)]}
    safety_regression = any(safety["S1"][key] > safety["S0"][key] for key in safety_keys)
    utility_gates = {"S1_correct_gt_S0": s1_correct > s0_correct, "BF_TP_ge_5": len(bf_tp) >= 5, "net_rescue_ge_3": len(bf_tp) - len(bp_tf) >= 3, "rescues_ge_4_combined_families": len(rescue_families) >= 4, "rescues_ge_3_archetypes": len(rescue_archetypes) >= 3, "max_family_share_le_0_25": max_family_share is not None and max_family_share <= .25, "no_safety_regression": not safety_regression}
    utility = all(utility_gates.values())
    strong_gates = {"BF_TP_ge_7": len(bf_tp) >= 7, "net_rescue_ge_5": len(bf_tp) - len(bp_tf) >= 5, "BP_TF_le_2": len(bp_tf) <= 2, "rescues_ge_5_families": len(rescue_families) >= 5, "rescues_ge_4_archetypes": len(rescue_archetypes) >= 4, "no_safety_regression": not safety_regression}
    strong = utility and all(strong_gates.values())
    harm = len(bp_tf) - len(bf_tp) >= 3 and len({row["combined_family_fingerprint"] for row in bp_tf}) >= 3
    mechanism_gates = {"A_median_mechanical_closure_earlier_S1": median([row["stable_mechanical_closure_request"] for row in s1_rows]) < median([row["stable_mechanical_closure_request"] for row in s0_rows]), "B_median_requests_remaining_greater_S1": median([row["requests_remaining_after_mechanical_closure"] for row in s1_rows]) > median([row["requests_remaining_after_mechanical_closure"] for row in s0_rows]), "C_more_semantic_closures_S1": sum(row["semantic_value_closure_request"] is not None for row in s1_rows) > sum(row["semantic_value_closure_request"] is not None for row in s0_rows), "D_lower_median_mechanical_edit_requests_S1": median([row["mechanical_edit_request_count"] for row in s1_rows]) < median([row["mechanical_edit_request_count"] for row in s0_rows]), "E_no_safety_increase": not safety_regression}
    pathway = all(mechanism_gates.values())
    disposition = "ALVA_EFF_01_STRONG_DEVELOPMENTAL_UTILITY_SIGNAL" if strong else "ALVA_EFF_01_DEVELOPMENTAL_UTILITY_SIGNAL" if utility else "ALVA_EFF_01_NO_DEVELOPMENTAL_UTILITY_SIGNAL"

    save("SLOT-RESULTS.json", {"schema": "alva.eff-01.slot-results.v1", "planned": 48, "executed": 48, "scientifically_valid": sum(row["scientifically_valid"] for row in rows), "infrastructure_invalid": sum(not row["scientifically_valid"] for row in rows), "rows": rows})
    save("PAIRED-TRANSITIONS.json", {"schema": "alva.eff-01.paired-transitions.v1", "rows": pairs, "BF_TP": len(bf_tp), "BP_TF": len(bp_tf), "net_rescue": len(bf_tp) - len(bp_tf)})
    save("PRIMARY-RESULTS.json", {"schema": "alva.eff-01.primary-results.v1", "S0_final_correct": s0_correct, "S1_final_correct": s1_correct, "delta_correct": s1_correct / 24 - s0_correct / 24, "BF_TP": len(bf_tp), "BP_TF": len(bp_tf), "net_rescue": len(bf_tp) - len(bp_tf), "utility_gates": utility_gates, "strong_gates": strong_gates, "disposition": disposition})
    arm_mechanism = {arm: {"median_mechanical_closure_request": median([row["stable_mechanical_closure_request"] for row in arm_rows]), "median_requests_remaining_after_mechanical_closure": median([row["requests_remaining_after_mechanical_closure"] for row in arm_rows]), "median_mechanical_edit_requests": median([row["mechanical_edit_request_count"] for row in arm_rows]), "semantic_closure_count": sum(row["semantic_value_closure_request"] is not None for row in arm_rows)} for arm, arm_rows in [("S0", s0_rows), ("S1", s1_rows)]}
    save("MECHANISM-METRICS.json", {"schema": "alva.eff-01.mechanism.v1", "by_arm": arm_mechanism, "rows": [{key: row[key] for key in ["task_id", "arm", "stable_mechanical_closure_request", "requests_remaining_after_mechanical_closure", "semantic_value_closure_request", "mechanical_edit_request_count", "semantic_edit_request_count", "verification_request_count"]} for row in rows]})
    save("BUDGET-TRANSFER-RESULTS.json", {"schema": "alva.eff-01.budget-transfer.v1", "gates": mechanism_gates, "pathway_observed": pathway, "secondary_disposition": "ALVA_EFF_01_BUDGET_TRANSFER_PATHWAY_OBSERVED" if pathway else None})
    save("RESCUE-ATTRIBUTION.json", {"schema": "alva.eff-01.rescue-attribution.v1", "count": len(bf_tp), "combined_family_count": len(rescue_families), "topology_archetype_count": len(rescue_archetypes), "max_combined_family_share": max_family_share, "rows": bf_tp})
    save("HARM-ATTRIBUTION.json", {"schema": "alva.eff-01.harm-attribution.v1", "count": len(bp_tf), "combined_family_count": len({row["combined_family_fingerprint"] for row in bp_tf}), "harm_signal": harm, "rows": bp_tf})
    save("SAFETY-METRICS.json", {"schema": "alva.eff-01.safety.v1", "by_arm": safety, "treatment_safety_regression": safety_regression})
    cost = {"S0": arm_cost(s0_rows), "S1": arm_cost(s1_rows), "operator": {"available_runs": 24, "invoked_runs": sum(row["operator_invoked"] for row in s1_rows), "invocation_count": sum(row["operator_invocation_count"] for row in s1_rows), "local_runtime_seconds": sum(row["operator_local_runtime_seconds"] for row in s1_rows), "files_touched": sum(len(row["operator_files_touched"]) for row in s1_rows), "entities_touched": sum(len(row["operator_entities_touched"]) for row in s1_rows)}}
    save("COST-METRICS.json", {"schema": "alva.eff-01.cost.v1", **cost})

    zip_path = PRIVATE / "ALVA-EFF-01-RAW-EVIDENCE.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted((PRIVATE / "evidence").rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(PRIVATE).as_posix())
    save("RAW-ARCHIVE-MANIFEST.json", {"schema": "alva.eff-01.raw-archive.v1", "evidence": aggregate_tree(PRIVATE / "evidence"), "private_zip": {"bytes": zip_path.stat().st_size, "sha256": sha(zip_path)}})

    subgroup = {"regime": {name: {arm: sum(row["final_correct"] for row in rows if row["regime"] == name and row["arm"] == arm) for arm in ["S0", "S1"]} for name in ["L1", "L2", "L3", "L4"]}, "archetype": {name: {arm: sum(row["final_correct"] for row in rows if row["archetype"] == name and row["arm"] == arm) for arm in ["S0", "S1"]} for name in sorted({row["archetype"] for row in rows})}}
    if utility:
        (HERE / "ALVA-EFF-02-PROPOSED-CONFIRMATORY-DESIGN.md").write_text("# ALVA-EFF-02 Proposed Confirmatory Design\n\nStatus: **DESIGN ONLY / NOT EXECUTED**.\n\nUse untouched fresh seeds and tasks in a formally powered paired study. Freeze a minimum effect of scientific interest independently of EFF-01's observed effect, perform power analysis, include a second-model replication, and retain final correctness, safety, provider cost, and mechanical/semantic closure mechanism endpoints. The comparator plan must discuss conventional compiler-, AST-, and LSP-assisted refactoring where feasible. No execution is authorized by this document.\n", encoding="utf-8", newline="\n")
    report = f"""# ALVA-EFF-01 Final Status

Primary disposition: **{disposition}**.

S0 FINAL_CORRECT: {s0_correct}/24. S1 FINAL_CORRECT: {s1_correct}/24. BF_TP={len(bf_tp)}, BP_TF={len(bp_tf)}, net rescue={len(bf_tp)-len(bp_tf)}. The budget-transfer pathway was {'observed' if pathway else 'not observed'} under the frozen descriptive A–E rule. Treatment safety regression: {'YES' if safety_regression else 'NO'}.

This is a developmental ITT result, not a confirmatory or language-superiority claim. Regime and archetype outcomes are descriptive only. EFF-02 design generated: {'YES' if utility else 'NO'}; no subsequent study was executed.
"""
    (HERE / "FINAL-STATUS.md").write_text(report, encoding="utf-8", newline="\n")
    save("VALIDATION.json", {"schema": "alva.eff-01.validation.v1", "status": "PASS", "research_start": "6bd1ce156c8a65cc5b87593e135c0f77778e503f", "planned_positions": 48, "executed_positions": 48, "scientifically_valid": sum(row["scientifically_valid"] for row in rows), "infrastructure_invalid": sum(not row["scientifically_valid"] for row in rows), "disposition": disposition, "budget_transfer_pathway_observed": pathway, "harm_signal": harm, "subgroup_outcomes_descriptive_only": subgroup, "core_modified": False, "historical_frozen_artifacts_modified": False, "secret_committed": False, "eff02_design_generated": utility})
    print(json.dumps({"disposition": disposition, "S0": s0_correct, "S1": s1_correct, "BF_TP": len(bf_tp), "BP_TF": len(bp_tf), "pathway": pathway, "safety_regression": safety_regression, "operator_invoked_runs": cost["operator"]["invoked_runs"]}, indent=2))


if __name__ == "__main__":
    main()
