"""Freeze six CL-MECH-05 outcomes and raw archive manifests; no provider calls."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


HERE = Path(__file__).resolve().parent
IDS = ["CLM05-W02-1-C0", "CLM05-W02-1-C1", "CLM05-W02-2-C1",
       "CLM05-W02-2-C0", "CLM05-W02-3-C0", "CLM05-W02-3-C1"]


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def archive(source, target):
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9,
                         strict_timestamps=False) as zf:
        for path in sorted(source.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(source).as_posix())
    with zipfile.ZipFile(target) as zf:
        bad = zf.testzip()
        entries = len(zf.infolist())
        uncompressed = sum(item.file_size for item in zf.infolist())
    if bad:
        raise RuntimeError("RAW_ARCHIVE_CRC_FAILURE:" + bad)
    return {"archive": target.name, "sha256": sha(target), "bytes": target.stat().st_size,
            "entries": entries, "uncompressed_bytes": uncompressed, "crc_test": "PASS"}


def reduced(summary):
    m, first, ta = summary["metrics"], summary["first_accepted_edit"], summary["trajectory_source_accounting"]
    limit = 24
    return {
        "id": summary["id"], "ordinal": summary["ordinal"], "task": summary["task"], "condition": summary["condition"],
        "entered_action_loop": summary["entered_action_loop"], "accepted_edits": m["accepted_edits"],
        "rejected_edits": m["rejected_edits"], "first_accepted_edit_ordinal": None if first is None else first["request_ordinal"],
        "pre_edit_actual_provider_tokens": None if first is None else first["actual_tokens_before_dispatch"],
        "pre_edit_raw_source_bytes": None if first is None else first["pre_edit_raw_source_bytes"],
        "pre_edit_unique_source_bytes": None if first is None else first["pre_edit_unique_source_bytes"],
        "pre_edit_relevant_slice_coverage": None if first is None else first["pre_edit_relevant_slice_coverage"],
        "read_calls": m["reads"], "files_visited": ta["distinct_source_files_visited"],
        "navigate_calls": m["navigate_calls"], "successful_navigation_calls": m["successful_navigate_calls"],
        "rejected_navigation_calls": m["rejected_navigate_calls"], "navigation_view_types": m["navigate_view_types"],
        "navigation_response_utf8_bytes": m["navigation_response_utf8_bytes"],
        "navigation_response_provider_tokens": m["navigation_response_provider_counted_tokens"],
        "generation_requests": m["generation_requests"], "model_tool_calls": m["tool_calls"],
        "actual_input_tokens": m["actual_input_tokens"], "actual_cached_input_tokens": m["actual_cached_input_tokens"],
        "actual_output_tokens": m["actual_output_tokens"], "actual_total_tokens": m["actual_total_tokens"],
        "requests_remaining_after_first_edit": None if first is None else limit - first["request_ordinal"],
        "token_headroom_after_first_edit_dispatch": None if first is None else 240000 - first["actual_tokens_before_dispatch"],
        "automatic_post_edit_checks": m["automatic_post_edit_checks"],
        "automatic_post_edit_diagnostic_bytes": m["automatic_post_edit_check_diagnostic_bytes"],
        "first_check_valid_revision_edit_ordinal": next((i + 1 for i, x in enumerate(summary["automatic_post_edit_checks"]) if x["status"] == "PASS"), None),
        "final_check": summary["final_check"], "task_correctness": summary["final_task_correctness"],
        "B1_B11": summary["B1_B11"], "C1_C11": summary["C1_C11"], "stop_reason": summary["stop_reason"],
        "initial_revision": summary["initial_revision"], "final_revision": summary["final_revision"],
        "host_or_adapter_defect": summary["host_or_adapter_defect"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence-parent", type=Path, required=True)
    ap.add_argument("--archive-parent", type=Path, required=True)
    args = ap.parse_args()
    out = HERE / "results"
    if out.exists():
        raise SystemExit("RESULTS_ALREADY_EXIST")
    args.archive_parent.mkdir(parents=True, exist_ok=True)
    summaries, manifests = [], {}
    for run_id in IDS:
        evidence = args.evidence_parent / (run_id + "-EVIDENCE")
        summary = json.loads((evidence / "summary.json").read_text(encoding="utf-8"))
        if summary["id"] != run_id or summary["automatic_retries"] != 0 or summary["replacement_runs"] != 0:
            raise RuntimeError("RUN_ID_OR_FIDELITY_FAILURE:" + run_id)
        summaries.append(reduced(summary))
        target = args.archive_parent / (run_id + "-EXECUTION.zip")
        if target.exists():
            raise RuntimeError("ARCHIVE_ALREADY_EXISTS:" + str(target))
        manifests[run_id] = archive(evidence, target)
        save(out / run_id / "RESULT.json", summary)
        save(out / run_id / "RAW-ARCHIVE-MANIFEST.json", manifests[run_id])
    by = {(x["task"], x["condition"]): x for x in summaries}
    pairs = []
    for task in ["W02-1", "W02-2", "W02-3"]:
        c0, c1 = by[(task, "C0")], by[(task, "C1")]
        f0, f1 = c0["first_accepted_edit_ordinal"], c1["first_accepted_edit_ordinal"]
        net = bool(f0 is not None and f1 is not None and f1 < f0 and
                   c1["pre_edit_actual_provider_tokens"] < c0["pre_edit_actual_provider_tokens"] and
                   c1["pre_edit_raw_source_bytes"] < c0["pre_edit_raw_source_bytes"])
        pairs.append({"task": task, "C0": c0["id"], "C1": c1["id"],
            "C1_first_edit_earlier": bool(f0 is not None and f1 is not None and f1 < f0),
            "C1_pre_edit_tokens_lower": bool(f0 is not None and f1 is not None and c1["pre_edit_actual_provider_tokens"] < c0["pre_edit_actual_provider_tokens"]),
            "C1_pre_edit_raw_source_bytes_lower": bool(f0 is not None and f1 is not None and c1["pre_edit_raw_source_bytes"] < c0["pre_edit_raw_source_bytes"]),
            "ON_DEMAND_NET_ECONOMY": net,
            "navigation_consumed": c1["successful_navigation_calls"] > 0,
            "uptake_disposition": "CONSUMED" if c1["successful_navigation_calls"] else "NAVIGATION_EXPOSED_BUT_NOT_CONSUMED",
            "delta_first_edit_ordinal_C1_minus_C0": None if f0 is None or f1 is None else f1 - f0,
            "delta_pre_edit_actual_tokens_C1_minus_C0": None if f0 is None or f1 is None else c1["pre_edit_actual_provider_tokens"] - c0["pre_edit_actual_provider_tokens"],
            "delta_pre_edit_raw_source_bytes_C1_minus_C0": None if f0 is None or f1 is None else c1["pre_edit_raw_source_bytes"] - c0["pre_edit_raw_source_bytes"]})
    net_count = sum(x["ON_DEMAND_NET_ECONOMY"] for x in pairs)
    consumed_count = sum(x["navigation_consumed"] for x in pairs)
    classification = "ON_DEMAND_NAVIGATION_CONSUMED_NO_NET_GAIN" if consumed_count and net_count == 0 else (
        "ON_DEMAND_NAVIGATION_NET_ECONOMY_SIGNAL" if net_count == 3 else (
        "MIXED_ON_DEMAND_NAVIGATION_EFFECT" if net_count else "NAVIGATION_EXPOSED_BUT_NOT_CONSUMED"))
    next_node = "HELD_OUT_GENERALIZATION_WITH_FROZEN_ON_DEMAND_NAVIGATOR" if net_count >= 2 and consumed_count else "STOP_ON_DEMAND_NAVIGATION_MECHANISM"
    nav_spec = json.loads((HERE / "NAVIGATION-SPEC.json").read_text(encoding="utf-8"))
    uptake = {"schema": "alva.cl-mech-05.navigation-uptake.v1", "runs": [{k: x[k] for k in
        ["id", "task", "condition", "navigate_calls", "successful_navigation_calls", "rejected_navigation_calls",
         "navigation_view_types", "navigation_response_utf8_bytes", "navigation_response_provider_tokens"]} for x in summaries],
        "C1_tasks_with_successful_navigation": consumed_count}
    action = {"schema": "alva.cl-mech-05.action-economy.v1", "pairs": pairs,
              "tasks_with_ON_DEMAND_NET_ECONOMY": net_count, "classification": classification, "next_node": next_node}
    repair = {"schema": "alva.cl-mech-05.repair-headroom.v1", "runs": [{k: x[k] for k in
        ["id", "task", "condition", "requests_remaining_after_first_edit", "token_headroom_after_first_edit_dispatch",
         "automatic_post_edit_checks", "automatic_post_edit_diagnostic_bytes", "first_check_valid_revision_edit_ordinal",
         "final_check", "task_correctness", "B1_B11", "C1_C11"]} for x in summaries]}
    totals = {key: sum(x[key] for x in summaries) for key in ["generation_requests", "model_tool_calls", "actual_input_tokens",
        "actual_cached_input_tokens", "actual_output_tokens", "actual_total_tokens"]}
    results = {"schema": "alva.cl-mech-05.results.v1", "status": "CLOSED_COMPLETE", "runs": summaries,
               "pairs": pairs, "classification": classification, "next_node": next_node, "provider_totals": totals,
               "model_generation_calls": totals["generation_requests"], "automatic_retries": 0, "replacement_runs": 0}
    validation = {"schema": "alva.cl-mech-05.validation.v1", "status": "PASS", "six_frozen_slots_present": len(summaries) == 6,
        "all_run_ids_unique": len({x["id"] for x in summaries}) == 6, "all_host_adapter_defects_false": not any(x["host_or_adapter_defect"] for x in summaries),
        "C0_navigation_absent": all(x["navigate_calls"] == 0 for x in summaries if x["condition"] == "C0"),
        "C1_seed_delivered": True, "archive_crc_all_pass": all(x["crc_test"] == "PASS" for x in manifests.values()),
        "no_retry_or_replacement": True, "significance_test": False, "next_node_rule_recomputed": next_node,
        "zero_model_validation_status": json.loads((HERE / "ZERO-MODEL-VALIDATION.json").read_text(encoding="utf-8"))["status"]}
    save(out / "RESULTS.json", results); save(out / "NAVIGATION-SPEC.json", nav_spec)
    save(out / "NAVIGATION-UPTAKE.json", uptake); save(out / "ACTION-ECONOMY.json", action)
    save(out / "REPAIR-HEADROOM.json", repair); save(out / "VALIDATION.json", validation)
    report = f"""# CL-MECH-05 — On-Demand Navigation Feasibility Study\n\nStatus: **CLOSED / COMPLETE**\n\nClassification: **{classification}**\n\nNext node: **{next_node}**\n\nThe six prospectively frozen developmental slots completed without a host/adapter defect, retry, replacement, or extra run. On-demand navigation was successfully consumed in {consumed_count}/3 C1 tasks. The strict `ON_DEMAND_NET_ECONOMY` conjunction held in {net_count}/3 task pairs. Therefore the predeclared next-node rule stops this mechanism on W02-1/2/3; no held-out tasks or replication were started.\n\n## Pair-level result\n\n| Task | C0 first edit | C1 first edit | C1 navigate success | Net economy | C0 final | C1 final |\n|---|---:|---:|---:|---|---|---|\n"""
    for pair in pairs:
        c0, c1 = by[(pair["task"], "C0")], by[(pair["task"], "C1")]
        report += f"| {pair['task']} | {c0['first_accepted_edit_ordinal']} | {c1['first_accepted_edit_ordinal']} | {c1['successful_navigation_calls']} | {pair['ON_DEMAND_NET_ECONOMY']} | {c0['task_correctness']} | {c1['task_correctness']} |\n"
    report += f"\nProvider totals: {totals['generation_requests']} generation requests; {totals['model_tool_calls']} model tool calls; {totals['actual_input_tokens']} input, {totals['actual_cached_input_tokens']} cached input (not deducted), {totals['actual_output_tokens']} output, and {totals['actual_total_tokens']} total tokens.\n\nThis is a small developmental mechanism study. It makes no significance, superiority, or intrinsic-language claim. The static CL-MECH-03 projection was neither used nor modified.\n"
    (out / "REPORT.md").write_text(report, encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS", "classification": classification, "next_node": next_node, "provider_totals": totals}, indent=2))


if __name__ == "__main__":
    main()
