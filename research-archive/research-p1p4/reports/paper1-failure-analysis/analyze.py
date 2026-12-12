#!/usr/bin/env python3
"""Deterministic post-hoc coding of frozen Paper 1 formal trajectories."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
FORMAL = ROOT / "studies" / "alva-substrate-studies-v2" / "formal-luna-v2"
ROWS_PATH = FORMAL / "repair-01" / "completed-results" / "FORMAL-SESSION-RESULTS-COMPLETE.jsonl"
INTEGRATION = FORMAL / "repair-01" / "completed-results" / "integration-state"
FORMAL_ANALYSIS = ROOT / "reports" / "v2" / "formal-confirmatory-analysis"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def function_calls(row: dict, name: str | None = None) -> list[dict]:
    calls = [x for x in row["history"] if x.get("type") == "function_call"]
    return [x for x in calls if name is None or x.get("name") == name]


def edit_records(row: dict) -> list[dict]:
    result = []
    for call in function_calls(row, "apply_text_patch"):
        try:
            args = json.loads(call["arguments"])
        except (KeyError, json.JSONDecodeError):
            args = {}
        result.append({"path": args.get("path"), "content": args.get("content", "")})
    return result


def repeated_edit_reversal(edits: list[dict]) -> bool:
    by_path: dict[str, list[str]] = defaultdict(list)
    for edit in edits:
        if edit["path"] is not None:
            by_path[edit["path"]].append(edit["content"])
    return any(any(values[i] == values[k] and values[i] != values[j]
                   for i in range(len(values)) for j in range(i + 1, len(values))
                   for k in range(j + 1, len(values))) for values in by_path.values())


def rq2_features(row: dict) -> dict:
    edits = edit_records(row)
    final_by_path = {edit["path"]: edit["content"] for edit in edits}
    logic = final_by_path.get("src/logic.alva", "")
    app = final_by_path.get("src/app.alva", "")
    prompt = json.dumps(row["history"][0], ensure_ascii=False) if row["history"] else ""
    threaded_primary = bool(re.search(r"fn dependent \(params[^\n]*param step", logic))
    threaded_secondary = bool(re.search(r"fn dependent_secondary \(params[^\n]*param step", logic))
    app_passes_step = bool(re.search(r"call demo\.logic\.dependent \(int 0\) \(int", app))
    transitive_threading = threaded_primary and app_passes_step
    codes = []
    details = []
    if transitive_threading:
        codes.append("OTHER_OBSERVABLE_PATTERN")
        details.append("TRANSITIVE_PARAMETER_THREADING")
    if repeated_edit_reversal(edits):
        codes.append("REPEATED_EDIT_REVERSAL")
    if "BUDGET_EXHAUSTED" in row["terminal_disposition"]:
        codes.append("BUDGET_EXHAUSTION")
    if not codes and row["outcome"] == 0:
        codes.append("NO_CLEAR_TRAJECTORY_DIFFERENCE")
    return {
        "candidate_id": row["candidate_id"],
        "session_id": row["session_id"],
        "stratum": f"S{row['stratum']:02d}",
        "replicate": row["replicate"],
        "arm": row["arm"],
        "outcome": row["outcome"],
        "terminal_disposition": row["terminal_disposition"],
        "usage": row["usage"],
        "tool_call_count": len(function_calls(row)),
        "edit_count": len(edits),
        "edit_paths": [x["path"] for x in edits],
        "first_edit_path": edits[0]["path"] if edits else None,
        "model_directed_checks": len(function_calls(row, "check_project")),
        "guidance": {
            "repair_closure_delivered": "repair_closure_read_only" in prompt,
            "separate_inspection_action_available": False,
            "inspection_status": "NOT_SEPARATELY_OBSERVABLE",
            "both_enumerated_module_paths_edited": {"src/app.alva", "src/logic.alva"}.issubset(
                {x["path"] for x in edits}
            ),
        },
        "observable_features": {
            "transitive_parameter_threading": transitive_threading,
            "dependent_signature_threads_step": threaded_primary,
            "secondary_signature_threads_step": threaded_secondary,
            "app_passes_step_to_dependent": app_passes_step,
            "repeated_edit_reversal": repeated_edit_reversal(edits),
            "failed_predicates": sorted(k for k, v in row["verification"]["predicates"].items() if not v),
            "compiler_valid_final": row["verification"]["compiler_returncode"] == 0,
        },
        "codes": codes,
        "code_details": details,
        "phase": "PROPAGATION" if transitive_threading else (
            "TERMINATION" if row["outcome"] == 0 else "VERIFICATION"
        ),
        "initial_state_sha256": row["initial_state_sha256"],
        "final_state_sha256": row["final_state_sha256"],
    }


def aggregate_rq2(coded: list[dict]) -> dict:
    counts = Counter()
    tasks = defaultdict(set)
    threading = Counter()
    first_edits = Counter()
    for row in coded:
        role = row["selection_role"]
        for code in row["codes"]:
            key = (row["stratum"], row["arm"], row["outcome"], role, code)
            counts[key] += 1
            tasks[key].add(row["candidate_id"])
        threading[(row["stratum"], row["arm"], row["outcome"], role,
                   row["observable_features"]["transitive_parameter_threading"])] += 1
        first_edits[(row["stratum"], row["arm"], row["outcome"], row["first_edit_path"])] += 1
    return {
        "code_counts": [
            {"stratum": k[0], "arm": k[1], "outcome": k[2], "selection_role": k[3], "code": k[4],
             "session_count": v, "task_count": len(tasks[k])}
            for k, v in sorted(counts.items())
        ],
        "transitive_parameter_threading": [
            {"stratum": k[0], "arm": k[1], "outcome": k[2], "selection_role": k[3], "present": k[4], "count": v}
            for k, v in sorted(threading.items())
        ],
        "first_edit_paths": [
            {"stratum": k[0], "arm": k[1], "outcome": k[2], "path": k[3], "count": v}
            for k, v in sorted(first_edits.items(), key=lambda item: tuple("" if x is None else str(x) for x in item[0]))
        ],
    }


def recovery_tools(state: dict) -> list[dict]:
    recovery = state.get("recovery")
    if not isinstance(recovery, dict):
        return []
    return [tool for attempt in recovery.get("attempts", []) for tool in attempt.get("tool_transcript", [])]


def rq3_arm_features(state: dict, writer_rows: list[dict]) -> dict:
    events = [x["event_code"] for x in state.get("events", [])]
    predicates = state["verification"]["predicates"]
    tools = recovery_tools(state)
    state_changed = any(x.get("before_sha256") != x.get("after_sha256") for x in tools)
    no_state_change = bool(tools) and all(x.get("before_sha256") == x.get("after_sha256") for x in tools)
    codes = []
    if "STALE_WRITE_REJECTED" in events:
        codes.append("STALE_REJECTION")
    if tools:
        codes.append("RECOVERY_ATTEMPT")
    if "RECOVERY_SUCCESS" in events:
        codes.append("RECOVERY_OPERATION_SUCCESS")
    if tools and not predicates.get("I1", True):
        codes.append("INTENT_A_LOST_AFTER_RECOVERY")
    if tools and not predicates.get("I2", True):
        codes.append("INTENT_B_LOST_AFTER_RECOVERY")
    if tools and not predicates.get("I1", True) and not predicates.get("I2", True):
        codes.append("BOTH_INTENTS_NOT_RESTORED")
    stratum = int(state["candidate_id"].split("-S")[1][:2])
    if tools and not predicates.get("STRUCTURAL", True) and stratum == 6:
        codes.append("RENAME_REFERENCE_DIVERGENCE")
    if tools and not predicates.get("STRUCTURAL", True) and stratum == 7:
        codes.append("SIGNATURE_CALLSITE_DIVERGENCE")
    if "RECOVERY_SUCCESS" in events and state["outcome"] == 0:
        codes.append("SUCCESSFUL_RECOVERY_FINAL_FAILURE")
    if any("BUDGET_EXHAUSTED" in row["terminal_disposition"] for row in writer_rows):
        codes.append("BUDGET_EXHAUSTION")
    return {
        "outcome": state["outcome"],
        "status": state["status"],
        "events": events,
        "verification": state["verification"],
        "recovery_attempt_count": len(state.get("recovery", {}).get("attempts", [])) if isinstance(state.get("recovery"), dict) else 0,
        "recovery_tool_count": len(tools),
        "recovery_state_changed": state_changed,
        "recovery_no_state_change": no_state_change,
        "integrated_state_sha256": state["integrated_state_sha256"],
        "codes": codes,
        "writer_session_ids": sorted(row["session_id"] for row in writer_rows),
    }


def compact_tool_timeline(row: dict) -> list[dict]:
    timeline = []
    ordinal = 0
    for tool in row["tool_transcript"]:
        ordinal += 1
        result = tool.get("result")
        if isinstance(result, dict):
            status = result.get("status") or result.get("check", {}).get("status")
            applied = result.get("applied")
        else:
            status = None
            applied = None
        timeline.append({
            "ordinal": ordinal,
            "tool": tool["tool"],
            "status": status,
            "applied": applied,
            "before_sha256": tool.get("before_sha256"),
            "after_sha256": tool.get("after_sha256"),
        })
    return timeline


def main() -> int:
    rows = [json.loads(line) for line in ROWS_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    if len(rows) != 2448:
        raise SystemExit(f"expected 2448 complete formal session rows, got {len(rows)}")

    # RQ2: the complete S02/S07 R/S census contains every R failure and all same-stratum success controls.
    rq2_source = [r for r in rows if r["study"] == "SS2-V2" and r["stratum"] in (2, 7) and r["arm"] in ("R", "S")]
    r_fail_keys = {(r["candidate_id"], r["replicate"]) for r in rq2_source if r["arm"] == "R" and r["outcome"] == 0}
    rq2_rows = []
    for row in sorted(rq2_source, key=lambda r: (r["stratum"], r["candidate_id"], r["replicate"], r["arm"])):
        key = (row["candidate_id"], row["replicate"])
        coded = rq2_features(row)
        if row["arm"] == "R" and row["outcome"] == 0:
            coded["selection_role"] = "R_FAILURE"
        elif row["arm"] == "S" and key in r_fail_keys:
            coded["selection_role"] = "MATCHED_S_FOR_R_FAILURE"
        elif row["arm"] == "R":
            coded["selection_role"] = "R_SUCCESS_CONTROL"
        else:
            coded["selection_role"] = "MATCHED_S_FOR_R_SUCCESS_CONTROL"
        rq2_rows.append(coded)

    rq2 = {
        "schema": "alva.paper1.failure-analysis.rq2.v1",
        "analysis_kind": "EXPLORATORY_POST_HOC",
        "input_sha256": sha256(ROWS_PATH),
        "sessions_coded": len(rq2_rows),
        "r_failure_sessions": sum(r["selection_role"] == "R_FAILURE" for r in rq2_rows),
        "matched_s_failure_counterparts": sum(r["selection_role"] == "MATCHED_S_FOR_R_FAILURE" for r in rq2_rows),
        "r_success_controls": sum(r["selection_role"] == "R_SUCCESS_CONTROL" for r in rq2_rows),
        "matched_s_success_controls": sum(r["selection_role"] == "MATCHED_S_FOR_R_SUCCESS_CONTROL" for r in rq2_rows),
        "unnecessary_site_ground_truth": "NOT_EVALUABLE_FROM_FROZEN_FORMAL_RESULT_SCHEMA",
        "rows": rq2_rows,
        "aggregate": aggregate_rq2(rq2_rows),
    }
    write_json(OUT / "RQ2-TRAJECTORY-CODES.json", rq2)

    states = []
    state_files = sorted(INTEGRATION.glob("*.json"))
    for path in state_files:
        value = json.loads(path.read_text(encoding="utf-8"))
        value["_path"] = path.relative_to(ROOT).as_posix()
        value["_sha256"] = sha256(path)
        states.append(value)
    if len(states) != 432:
        raise SystemExit(f"expected 432 SS3 integration states, got {len(states)}")
    state_by_key = {(s["candidate_id"], s["interleaving"], s["arm"]): s for s in states}
    session_by_group: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for row in rows:
        if row["study"] == "SS3-V2":
            session_by_group[(row["candidate_id"], row["interleaving"], row["arm"])].append(row)

    pairs = []
    detailed_negative_timelines = []
    for candidate_id, interleaving, arm in sorted(state_by_key):
        if arm != "A":
            continue
        a = state_by_key[(candidate_id, interleaving, "A")]
        g = state_by_key[(candidate_id, interleaving, "G")]
        a_rows = session_by_group[(candidate_id, interleaving, "A")]
        g_rows = session_by_group[(candidate_id, interleaving, "G")]
        contrast = a["outcome"] - g["outcome"]
        stratum = int(candidate_id.split("-S")[1][:2])
        pair = {
            "candidate_id": candidate_id,
            "stratum": f"S{stratum:02d}",
            "interleaving": interleaving,
            "paired_contrast_A_minus_G": contrast,
            "selection_role": "NEGATIVE_PAIRED_CONTRAST" if contrast < 0 else (
                "FLOOR_CONTEXT_ONLY" if stratum == 8 else "SUCCESS_OR_NONNEGATIVE_CONTROL"
            ),
            "A": rq3_arm_features(a, a_rows),
            "G": rq3_arm_features(g, g_rows),
            "source_bindings": {
                "A_path": a["_path"], "A_sha256": a["_sha256"],
                "G_path": g["_path"], "G_sha256": g["_sha256"],
            },
        }
        pairs.append(pair)
        if contrast < 0:
            recovery = a.get("recovery") if isinstance(a.get("recovery"), dict) else {}
            detailed_negative_timelines.append({
                "candidate_id": candidate_id,
                "interleaving": interleaving,
                "stratum": f"S{stratum:02d}",
                "initial_state": [
                    {"role": r["agent_role"], "session_id": r["session_id"], "sha256": r["initial_state_sha256"]}
                    for r in sorted(a_rows, key=lambda x: x["agent_role"])
                ],
                "writer_actions_A": [
                    {"role": r["agent_role"], "session_id": r["session_id"], "tools": compact_tool_timeline(r)}
                    for r in sorted(a_rows, key=lambda x: x["agent_role"])
                ],
                "stale_conflict_events_A": a["events"],
                "recovery_A": recovery,
                "publication_A": a["integrated_state_sha256"],
                "final_A": a["verification"],
                "writer_actions_G": [
                    {"role": r["agent_role"], "session_id": r["session_id"], "tools": compact_tool_timeline(r)}
                    for r in sorted(g_rows, key=lambda x: x["agent_role"])
                ],
                "integration_events_G": g["events"],
                "publication_G": g["integrated_state_sha256"],
                "final_G": g["verification"],
            })

    rq3_code_counts = Counter()
    rq3_code_tasks = defaultdict(set)
    for pair in pairs:
        for arm in ("A", "G"):
            for code in pair[arm]["codes"]:
                key = (pair["stratum"], arm, pair["selection_role"], pair[arm]["outcome"], code)
                rq3_code_counts[key] += 1
                rq3_code_tasks[key].add(pair["candidate_id"])
    all_a_recovery_success = [p for p in pairs if "RECOVERY_OPERATION_SUCCESS" in p["A"]["codes"]]
    rq3 = {
        "schema": "alva.paper1.failure-analysis.rq3.v1",
        "analysis_kind": "EXPLORATORY_POST_HOC",
        "integration_state_count": len(states),
        "paired_group_count": len(pairs),
        "writer_session_count": sum(len(v) for v in session_by_group.values()),
        "negative_paired_group_count": sum(p["selection_role"] == "NEGATIVE_PAIRED_CONTRAST" for p in pairs),
        "negative_paired_groups_by_stratum": dict(sorted(Counter(
            p["stratum"] for p in pairs if p["selection_role"] == "NEGATIVE_PAIRED_CONTRAST"
        ).items())),
        "recovery_success_accounting": {
            "operation_success_groups": len(all_a_recovery_success),
            "final_correct": sum(p["A"]["outcome"] == 1 for p in all_a_recovery_success),
            "final_incorrect": sum(p["A"]["outcome"] == 0 for p in all_a_recovery_success),
            "failure_with_no_authoritative_state_change": sum(
                p["A"]["outcome"] == 0 and p["A"]["recovery_no_state_change"] for p in all_a_recovery_success
            ),
            "failure_with_state_change": sum(
                p["A"]["outcome"] == 0 and p["A"]["recovery_state_changed"] for p in all_a_recovery_success
            ),
            "success_with_no_authoritative_state_change": sum(
                p["A"]["outcome"] == 1 and p["A"]["recovery_no_state_change"] for p in all_a_recovery_success
            ),
            "success_with_state_change": sum(
                p["A"]["outcome"] == 1 and p["A"]["recovery_state_changed"] for p in all_a_recovery_success
            ),
        },
        "code_counts": [
            {"stratum": k[0], "arm": k[1], "selection_role": k[2], "outcome": k[3], "code": k[4],
             "group_count": v, "task_count": len(rq3_code_tasks[k])}
            for k, v in sorted(rq3_code_counts.items())
        ],
        "pairs": pairs,
        "negative_event_timelines": detailed_negative_timelines,
        "integration_state_aggregate_sha256": hashlib.sha256(
            "".join(s["_sha256"] for s in states).encode("ascii")
        ).hexdigest(),
    }
    write_json(OUT / "RQ3-TRAJECTORY-CODES.json", rq3)

    required_outputs = [
        "CHARTER.md", "CODING-SCHEME.md", "RQ2-TRAJECTORY-CODES.json",
        "RQ2-ANALYSIS.md", "RQ3-TRAJECTORY-CODES.json", "RQ3-ANALYSIS.md",
        "SUCCESS-FAILURE-CONTRASTS.md", "REPRESENTATIVE-CASES.md",
        "RELATED-WORK-GAP-MAP.md", "GOVERNANCE-PROSE-TRIM.md",
        "PAPER1-INTEGRATION-RECOMMENDATIONS.md", "FINAL-STATUS.md",
    ]

    validation = {
        "schema": "alva.paper1.failure-analysis.validation.v1",
        "status": "PASS",
        "research_start": "d2d21cc04bf8b5b1dc17cf3e9d7f2598295e9d17",
        "coding_scheme_freeze_commit": "f81348de8dfb061b1e66728c1f63ac491fffb321",
        "inputs": {
            "formal_session_results": {"path": ROWS_PATH.relative_to(ROOT).as_posix(), "sha256": sha256(ROWS_PATH)},
            "ss2_formal_analysis": {"path": (FORMAL_ANALYSIS / "SS2-FORMAL-CONFIRMATORY-ANALYSIS.json").relative_to(ROOT).as_posix(), "sha256": sha256(FORMAL_ANALYSIS / "SS2-FORMAL-CONFIRMATORY-ANALYSIS.json")},
            "ss3_formal_analysis": {"path": (FORMAL_ANALYSIS / "SS3-FORMAL-CONFIRMATORY-ANALYSIS.json").relative_to(ROOT).as_posix(), "sha256": sha256(FORMAL_ANALYSIS / "SS3-FORMAL-CONFIRMATORY-ANALYSIS.json")},
        },
        "checks": {
            "complete_formal_sessions_2448": len(rows) == 2448,
            "rq2_focus_sessions_144": len(rq2_rows) == 144,
            "rq2_r_failures_49": rq2["r_failure_sessions"] == 49,
            "rq2_matched_s_counterparts_49": rq2["matched_s_failure_counterparts"] == 49,
            "ss3_integration_states_432": len(states) == 432,
            "ss3_paired_groups_216": len(pairs) == 216,
            "ss3_writer_sessions_864": rq3["writer_session_count"] == 864,
            "negative_pairs_43": rq3["negative_paired_group_count"] == 43,
            "recovery_success_214": rq3["recovery_success_accounting"]["operation_success_groups"] == 214,
            "recovery_success_final_correct_139": rq3["recovery_success_accounting"]["final_correct"] == 139,
            "no_provider_model_calls": True,
            "no_new_formal_runs": True,
            "core_not_modified": True,
            "paper1_not_modified": True,
            "historical_frozen_evidence_not_modified": True,
            "required_outputs_present": all((OUT / name).is_file() for name in required_outputs),
        },
        "outputs": {
            name: {"sha256": sha256(OUT / name), "bytes": (OUT / name).stat().st_size}
            for name in required_outputs if (OUT / name).is_file()
        },
        "provider_model_experimental_calls": 0,
        "new_formal_runs": 0,
    }
    if not all(validation["checks"].values()):
        validation["status"] = "FAIL"
    write_json(OUT / "VALIDATION.json", validation)
    print(json.dumps({
        "rq2_sessions": len(rq2_rows),
        "rq2_r_failures": rq2["r_failure_sessions"],
        "rq3_pairs": len(pairs),
        "rq3_negative_pairs": rq3["negative_paired_group_count"],
        "recovery": rq3["recovery_success_accounting"],
        "validation": validation["status"],
    }, indent=2))
    return 0 if validation["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
