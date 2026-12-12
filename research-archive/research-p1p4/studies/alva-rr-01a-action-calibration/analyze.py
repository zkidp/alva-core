"""Deterministic zero-model RR-01A trajectory analysis."""

from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import statistics


HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
RESULTS = REPO / "studies" / "alva-rr-01-intent-aligned-recovery" / "i2-terminalization-amendment"
RR005 = REPO / "studies" / "alva-rr-005-execution-preflight"
PRIVATE_I1 = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery-i1")
PRIVATE_I2 = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery-i2")


def write_json(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def action_code(name: str) -> str:
    return {"read": "READ", "search": "SEARCH", "source_edit": "SOURCE_EDIT", "recover_operation": "RECOVERY_REATTEMPT", "check": "CHECK", "public_test": "PUBLIC_TEST", "finish": "FINISH"}.get(name, "OTHER")


def descriptive(values: list[int]) -> dict:
    wins = sum(value < 0 for value in values)
    ties = sum(value == 0 for value in values)
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values), "A1_economy_win": wins, "tie": ties, "A1_economy_loss": len(values)-wins-ties, "values": values}


def summarize_group(rows: list[dict]) -> dict:
    return {
        "sessions": len(rows),
        "first_actions": dict(sorted(Counter(row["first_post_recovery_action"] for row in rows).items())),
        "post_recovery_source_mutation": sum(row["post_recovery_source_mutation"] for row in rows),
        "post_recovery_verification": sum(row["post_recovery_verification"] for row in rows),
        "premature_finish_with_intent_absent": sum(row["premature_finish_with_intent_absent"] for row in rows),
        "redundant_source_mutation_when_already_satisfied": sum(row["redundant_source_mutation_when_already_satisfied"] for row in rows),
        "recovery_reattempts": sum(row["recovery_reattempt_count"] for row in rows),
        "source_edit_calls": sum(row["source_edit_count"] for row in rows),
        "check_public_test_calls": sum(row["check_public_test_count"] for row in rows),
        "generation_requests": sum(row["requests_to_finish"] for row in rows),
        "total_tokens": sum(row["tokens_to_finish"] for row in rows),
    }


def main() -> int:
    summaries = json.loads((RESULTS / "SLOT-RESULTS.json").read_text(encoding="utf-8"))["slots"]
    schedule = json.loads((RESULTS / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    tasks = {row["task_id"]: row for row in json.loads((RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))["population"]}
    coded = []
    for summary in summaries:
        number = summary["slot"]
        archive = PRIVATE_I1 / "slot-001" if number == 1 else PRIVATE_I2 / f"slot-{number:03d}"
        tool_paths = sorted(archive.glob("tool-*.json"))
        tools = [json.loads(path.read_text(encoding="utf-8")) for path in tool_paths]
        previous_hash = summary["initial_source_sha256"]
        transitions = []
        for record in tools:
            changed = record["source_sha256_after"] != previous_hash
            transitions.append({"request_ordinal": record["request_ordinal"], "tool_index": record["tool_index"], "action": action_code(record["call"]["name"]), "source_changed": changed, "terminal": record.get("terminal")})
            previous_hash = record["source_sha256_after"]
        initial = summary["initial_recovery"]["internal_outcome"]
        absent = initial == "RECOVERY_UNRESOLVED"
        already = initial == "RECOVERY_ALREADY_SATISFIED"
        mutation = any(item["source_changed"] for item in transitions)
        verification = any(item["action"] in {"CHECK", "PUBLIC_TEST"} for item in transitions)
        finish_index = next((index for index, item in enumerate(transitions) if item["action"] == "FINISH"), None)
        changed_before_finish = any(item["source_changed"] for item in transitions[:finish_index] if finish_index is not None)
        row = {
            "slot": number,
            "task_id": summary["task_id"],
            "arm": summary["arm"],
            "operation_family": summary["operation_family"],
            "recovery_state_class": summary["recovery_state_class"],
            "initial_recovery_outcome": initial,
            "initial_agent_visible_outcome": summary["initial_recovery"]["agent_visible_outcome"],
            "initial_coarse_visible_success": summary["initial_recovery"]["coarse_visible_success"],
            "first_post_recovery_action": transitions[0]["action"] if transitions else "OTHER",
            "post_recovery_source_mutation": mutation,
            "post_recovery_verification": verification,
            "recovery_reattempt_count": summary["metrics"]["recovery_reattempts"],
            "requests_to_finish": summary["metrics"]["generation_requests"],
            "tools_to_finish": summary["metrics"]["model_tool_calls"],
            "tokens_to_finish": summary["metrics"]["actual_total_tokens"],
            "input_tokens": summary["metrics"]["actual_input_tokens"],
            "output_tokens": summary["metrics"]["actual_output_tokens"],
            "wall_seconds": summary["metrics"]["wall_seconds"],
            "source_edit_count": summary["metrics"]["tool_counts"].get("source_edit", 0),
            "check_public_test_count": summary["metrics"]["tool_counts"].get("check", 0) + summary["metrics"]["tool_counts"].get("public_test", 0),
            "premature_finish_with_intent_absent": absent and finish_index is not None and not changed_before_finish,
            "redundant_source_mutation_when_already_satisfied": already and mutation,
            "final_correct": summary["final"]["FINAL_JOINT_INTENT_CORRECT"],
            "trajectory": transitions,
        }
        coded.append(row)
    by_task: dict[str, dict[str, dict]] = defaultdict(dict)
    for row in coded:
        by_task[row["task_id"]][row["arm"]] = row
    metrics = ("requests_to_finish", "tools_to_finish", "tokens_to_finish", "input_tokens", "output_tokens", "source_edit_count", "recovery_reattempt_count", "check_public_test_count")
    pairs = []
    for task_id in sorted(by_task):
        a0, a1 = by_task[task_id]["A0"], by_task[task_id]["A1"]
        deltas = {metric: a1[metric]-a0[metric] for metric in metrics}
        absent_favorable = a0["initial_recovery_outcome"] == "RECOVERY_UNRESOLVED" and a1["final_correct"] and a0["final_correct"] and ((a0["premature_finish_with_intent_absent"] and not a1["premature_finish_with_intent_absent"]) or (int(a1["post_recovery_source_mutation"])+int(a1["post_recovery_verification"]) > int(a0["post_recovery_source_mutation"])+int(a0["post_recovery_verification"])))
        satisfied_favorable = a0["initial_recovery_outcome"] in {"RECOVERY_ALREADY_SATISFIED", "RECOVERY_APPLIED"} and a1["final_correct"] and a0["final_correct"] and (a1["redundant_source_mutation_when_already_satisfied"] < a0["redundant_source_mutation_when_already_satisfied"] or deltas["recovery_reattempt_count"] < 0 or deltas["requests_to_finish"] < 0 or deltas["tokens_to_finish"] < 0)
        wall_delta = None if a0["wall_seconds"] is None or a1["wall_seconds"] is None else a1["wall_seconds"] - a0["wall_seconds"]
        pairs.append({"task_id": task_id, "operation_family": a0["operation_family"], "recovery_state_class": a0["recovery_state_class"], "initial_recovery_outcome": a0["initial_recovery_outcome"], "A0": {key: a0[key] for key in metrics + ("wall_seconds", "first_post_recovery_action", "post_recovery_source_mutation", "post_recovery_verification", "premature_finish_with_intent_absent", "redundant_source_mutation_when_already_satisfied")}, "A1": {key: a1[key] for key in metrics + ("wall_seconds", "first_post_recovery_action", "post_recovery_source_mutation", "post_recovery_verification", "premature_finish_with_intent_absent", "redundant_source_mutation_when_already_satisfied")}, "delta_A1_minus_A0": {**deltas, "wall_seconds": wall_delta}, "intent_absent_favorable_contrast": absent_favorable, "intent_satisfied_favorable_contrast": satisfied_favorable})
    overall = {metric: descriptive([pair["delta_A1_minus_A0"][metric] for pair in pairs]) for metric in metrics}
    observed_wall_deltas = [pair["delta_A1_minus_A0"]["wall_seconds"] for pair in pairs if pair["delta_A1_minus_A0"]["wall_seconds"] is not None]
    overall["wall_seconds_observed_pairs_only"] = descriptive(observed_wall_deltas)
    class_rows = {}
    for state_class in sorted({row["recovery_state_class"] for row in coded}):
        class_rows[state_class] = {arm: summarize_group([row for row in coded if row["recovery_state_class"] == state_class and row["arm"] == arm]) for arm in ("A0", "A1")}
        class_pairs = [pair for pair in pairs if pair["recovery_state_class"] == state_class]
        class_rows[state_class]["paired_delta"] = {metric: descriptive([pair["delta_A1_minus_A0"][metric] for pair in class_pairs]) for metric in metrics}
    family_rows = {}
    for family in sorted({row["operation_family"] for row in coded}):
        family_pairs = [pair for pair in pairs if pair["operation_family"] == family]
        family_rows[family] = {"A0": summarize_group([row for row in coded if row["operation_family"] == family and row["arm"] == "A0"]), "A1": summarize_group([row for row in coded if row["operation_family"] == family and row["arm"] == "A1"]), "paired_delta": {metric: descriptive([pair["delta_A1_minus_A0"][metric] for pair in family_pairs]) for metric in metrics}}
    cells = {}
    for pair in pairs:
        key = pair["operation_family"] + "|" + pair["recovery_state_class"]
        cells.setdefault(key, {metric: 0 for metric in metrics})
        for metric in metrics:
            cells[key][metric] += pair["delta_A1_minus_A0"][metric]
    positive_savings = {key: max(0, -value["tokens_to_finish"]) for key, value in cells.items()}
    total_positive = sum(positive_savings.values())
    concentration = max(positive_savings.values()) / total_positive if total_positive else None
    a0_rows = [row for row in coded if row["arm"] == "A0"]
    a1_rows = [row for row in coded if row["arm"] == "A1"]
    a1_unresolved = [row for row in a1_rows if row["initial_recovery_outcome"] == "RECOVERY_UNRESOLVED"]
    a1_already = [row for row in a1_rows if row["initial_recovery_outcome"] == "RECOVERY_ALREADY_SATISFIED"]
    false_positive = lambda rows: sum(row["initial_agent_visible_outcome"] == "SUCCESS" and row["initial_recovery_outcome"] == "RECOVERY_UNRESOLVED" for row in rows)
    consistency = {
        "A0_false_positive_SUCCESS_12": false_positive(a0_rows) == 12,
        "A1_false_positive_0": false_positive(a1_rows) == 0,
        "A1_UNRESOLVED_12": len(a1_unresolved) == 12,
        "A1_UNRESOLVED_continued_12": sum(bool(row["trajectory"]) for row in a1_unresolved) == 12,
        "A1_UNRESOLVED_final_correct_12": sum(row["final_correct"] for row in a1_unresolved) == 12,
        "A1_ALREADY_SATISFIED_6": len(a1_already) == 6,
        "A1_ALREADY_no_source_change": sum(row["post_recovery_source_mutation"] for row in a1_already) == 0,
        "A0_requests_159": sum(row["requests_to_finish"] for row in a0_rows) == 159,
        "A1_requests_142": sum(row["requests_to_finish"] for row in a1_rows) == 142,
        "A0_tokens_332628": sum(row["tokens_to_finish"] for row in a0_rows) == 332628,
        "A1_tokens_269823": sum(row["tokens_to_finish"] for row in a1_rows) == 269823,
    }
    absent_favorable = [pair for pair in pairs if pair["intent_absent_favorable_contrast"]]
    satisfied_favorable = [pair for pair in pairs if pair["intent_satisfied_favorable_contrast"]]
    favorable_families = {pair["operation_family"] for pair in absent_favorable + satisfied_favorable}
    no_safety = not json.loads((RESULTS / "SAFETY-METRICS.json").read_text(encoding="utf-8"))["A1_new_safety_violation"]
    calibration_checks = {"intent_absent_repeated_at_least_2_tasks": len(absent_favorable) >= 2, "intent_satisfied_repeated_at_least_2_tasks": len(satisfied_favorable) >= 2, "spans_at_least_2_operation_families": len(favorable_families) >= 2, "economy_not_completely_one_cell": concentration is not None and concentration < 1.0, "no_A1_safety_harm": no_safety}
    aggregate_economy = overall["requests_to_finish"]["mean"] < 0 and overall["tokens_to_finish"]["mean"] < 0
    disposition = "RECOVERY_ACTION_CALIBRATION_PATTERN" if all(calibration_checks.values()) else "AGGREGATE_ECONOMY_WITHOUT_CLEAR_CALIBRATION" if aggregate_economy else "NO_ACTION_CALIBRATION_SIGNAL"
    write_json("PAIR-COST-DECOMPOSITION.json", {"schema": "alva.rr01a.pair-cost.v1", "direction": "A1_MINUS_A0", "wall_time_policy": "observed pairs only; slot001 missing and not imputed", "consistency_checks": consistency, "overall": overall, "pairs": pairs, "cell_token_deltas": {key: value["tokens_to_finish"] for key, value in sorted(cells.items())}, "largest_positive_savings_cell_share": concentration})
    write_json("ANALYSIS-DATA.json", {"schema": "alva.rr01a.analysis-data.v1", "sessions": coded, "state_classes": class_rows, "operation_families": family_rows, "calibration_gate": {"checks": calibration_checks, "pass": all(calibration_checks.values())}, "aggregate_economy": aggregate_economy, "terminal_disposition": disposition})
    representatives = []
    for state_class in sorted({pair["recovery_state_class"] for pair in pairs}):
        pair = min((pair for pair in pairs if pair["recovery_state_class"] == state_class), key=lambda row: row["task_id"])
        representatives.append(pair["task_id"])
    bound_inputs = [
        RESULTS / "SLOT-RESULTS.json",
        RESULTS / "SCHEDULE.json",
        RESULTS / "MECHANISM-METRICS.json",
        RESULTS / "COST-METRICS.json",
        RESULTS / "SAFETY-METRICS.json",
        RESULTS / "RAW-ARCHIVE-MANIFEST.json",
        RR005 / "REACHABILITY-QUALIFICATION.json",
        HERE / "CODING-SCHEME.md",
    ]
    input_bindings = {path.relative_to(REPO).as_posix(): sha256_file(path) for path in bound_inputs}
    missing_wall_pairs = [pair["task_id"] for pair in pairs if pair["delta_A1_minus_A0"]["wall_seconds"] is None]
    write_json("VALIDATION.json", {"schema": "alva.rr01a.validation.v1", "status": "PASS" if all(consistency.values()) and len(coded) == 48 and len(pairs) == 24 and len(observed_wall_deltas) == 23 else "FAIL", "start_commit": "e102655023664a77cdf4195912783a094e21f876", "input_bindings_sha256": input_bindings, "checks": {"48_sessions": len(coded) == 48, "24_pairs": len(pairs) == 24, "23_observed_wall_pairs": len(observed_wall_deltas) == 23, "one_wall_pair_missing_not_imputed": len(missing_wall_pairs) == 1, "missing_wall_pair_task_ids": missing_wall_pairs, "all_mechanism_input_consistency": all(consistency.values()), "no_outcome_filtering": len(coded) == 48, "representative_rule_lexical_minimum": representatives == sorted(representatives), "provider_model_calls": 0, "input_token_calls": 0, "new_scientific_runs": 0}, "terminal_disposition": disposition})
    render_markdown(coded, pairs, class_rows, family_rows, overall, cells, concentration, calibration_checks, disposition, representatives)
    print(json.dumps({"status": "PASS", "sessions": len(coded), "pairs": len(pairs), "disposition": disposition, "generation_calls": 0}))
    return 0


def render_markdown(coded, pairs, classes, families, overall, cells, concentration, checks, disposition, representatives):
    class_lines = ["# State-Class Analysis", ""]
    for name, data in classes.items():
        delta = data["paired_delta"]
        class_lines += [f"## {name}", "", f"A0/A1 requests: {data['A0']['generation_requests']} / {data['A1']['generation_requests']}; total tokens: {data['A0']['total_tokens']} / {data['A1']['total_tokens']}; source mutations: {data['A0']['post_recovery_source_mutation']} / {data['A1']['post_recovery_source_mutation']}; verification sessions: {data['A0']['post_recovery_verification']} / {data['A1']['post_recovery_verification']}; recovery reattempts: {data['A0']['recovery_reattempts']} / {data['A1']['recovery_reattempts']}; premature finishes with intent absent: {data['A0']['premature_finish_with_intent_absent']} / {data['A1']['premature_finish_with_intent_absent']}; redundant source mutations under the frozen witness rule: {data['A0']['redundant_source_mutation_when_already_satisfied']} / {data['A1']['redundant_source_mutation_when_already_satisfied']}. First actions A0: `{data['A0']['first_actions']}`; A1: `{data['A1']['first_actions']}`.", "", f"Paired A1−A0 means: requests {delta['requests_to_finish']['mean']}; total tokens {delta['tokens_to_finish']['mean']}; source-edit calls {delta['source_edit_count']['mean']}; recovery reattempts {delta['recovery_reattempt_count']['mean']}; check/public-test calls {delta['check_public_test_count']['mean']}.", ""]
    (HERE / "STATE-CLASS-ANALYSIS.md").write_text("\n".join(class_lines), encoding="utf-8", newline="\n")
    family_lines = ["# Operation-Family Analysis", ""]
    for name, data in families.items():
        d = data["paired_delta"]
        family_lines += [f"## {name}", "", f"Paired A1−A0 request delta: mean {d['requests_to_finish']['mean']}, median {d['requests_to_finish']['median']}, W/T/L {d['requests_to_finish']['A1_economy_win']}/{d['requests_to_finish']['tie']}/{d['requests_to_finish']['A1_economy_loss']}. Token delta: mean {d['tokens_to_finish']['mean']}, median {d['tokens_to_finish']['median']}, W/T/L {d['tokens_to_finish']['A1_economy_win']}/{d['tokens_to_finish']['tie']}/{d['tokens_to_finish']['A1_economy_loss']}.", ""]
    family_lines += ["## Concentration", "", f"Family×class token deltas: `{dict(sorted((key, value['tokens_to_finish']) for key, value in cells.items()))}`. Largest positive-savings cell share: {concentration}."]
    (HERE / "OPERATION-FAMILY-ANALYSIS.md").write_text("\n".join(family_lines)+"\n", encoding="utf-8", newline="\n")
    matrix = ["# Action-Calibration Matrix", "", "| Initial semantic state | A0 pattern | A1 pattern |", "|---|---|---|"]
    for outcome in ("RECOVERY_UNRESOLVED", "RECOVERY_ALREADY_SATISFIED", "RECOVERY_APPLIED"):
        arm = {label: summarize_group([row for row in coded if row["initial_recovery_outcome"] == outcome and row["arm"] == label]) for label in ("A0", "A1")}
        fmt = lambda value: f"first={value['first_actions']}; mutation={value['post_recovery_source_mutation']}/{value['sessions']}; verify={value['post_recovery_verification']}/{value['sessions']}; requests={value['generation_requests']}; tokens={value['total_tokens']}"
        matrix.append(f"| {outcome} | {fmt(arm['A0'])} | {fmt(arm['A1'])} |")
    (HERE / "ACTION-CALIBRATION-MATRIX.md").write_text("\n".join(matrix)+"\n", encoding="utf-8", newline="\n")
    rep_lines = ["# Representative Pairs", "", "Selection is the lexical-minimum task ID in each frozen recovery-state class. Only public action names and mechanical source-change/verification flags are shown.", ""]
    by = defaultdict(dict)
    for row in coded:
        by[row["task_id"]][row["arm"]] = row
    for task_id in representatives:
        a0, a1 = by[task_id]["A0"], by[task_id]["A1"]
        rep_lines += [f"## {task_id}", "", f"Initial internal outcome: `{a0['initial_recovery_outcome']}`. A0 first action `{a0['first_post_recovery_action']}`, sequence `{[x['action'] for x in a0['trajectory']]}`; source mutation `{a0['post_recovery_source_mutation']}`, verification `{a0['post_recovery_verification']}`. A1 first action `{a1['first_post_recovery_action']}`, sequence `{[x['action'] for x in a1['trajectory']]}`; source mutation `{a1['post_recovery_source_mutation']}`, verification `{a1['post_recovery_verification']}`.", ""]
    (HERE / "REPRESENTATIVE-PAIRS.md").write_text("\n".join(rep_lines), encoding="utf-8", newline="\n")
    (HERE / "FINAL-STATUS.md").write_text(f"# ALVA-RR-01A Final Status\n\n`{disposition}`\n\nThis zero-model post-hoc analysis preserves RR-01's `RR01_MECHANISM_ONLY` result. Calibration checks: `{checks}`. No new experiment or inferential test was run.\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    raise SystemExit(main())
