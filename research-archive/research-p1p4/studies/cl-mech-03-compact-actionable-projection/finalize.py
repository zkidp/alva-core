"""Offline CL-MECH-03 finalizer. No provider or token-counter calls."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import zipfile

HERE = Path(__file__).resolve().parent


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


BASE = load_module("clmech03_finalize_base", HERE.parent / "cl-mech-02-immediate-post-edit-check" / "finalize.py")


def load(path): return json.loads(path.read_text(encoding="utf-8"))
def save(path, value): BASE.save(path, value)
def sha(path): return BASE.sha(path)


def check_valid(trace):
    return next((edit["edit_ordinal"] for edit in trace["accepted_edit_trace"]
                 if edit["automatic_check"] and edit["automatic_check"]["status"] == "PASS"), None)


def classify(pairs):
    earlier = [p for p in pairs if p["paired_earlier_action"]]
    gains, regressions = [], []
    for pair in pairs:
        c0, c1 = pair["C0"], pair["C1"]
        before = (c0["final_check"] == "PASS", c0["final_task_correctness"] == "PASS")
        after = (c1["final_check"] == "PASS", c1["final_task_correctness"] == "PASS")
        gains.append(after > before); regressions.append(after < before)
    if len(earlier) >= 2 and any(gains) and not any(regressions):
        return "COMPACT_PROJECTION_EARLIER_ACTION_AND_CLOSURE_SIGNAL"
    if len(earlier) >= 2 and not any(gains):
        return "COMPACT_PROJECTION_EARLIER_ACTION_BUT_NO_CLOSURE_GAIN"
    if len(earlier) >= 2:
        return "COMPACT_PROJECTION_EARLIER_ACTION_SIGNAL"
    if not earlier:
        return "COMPACT_PROJECTION_NO_EARLIER_ACTION_SIGNAL"
    return "MIXED_COMPACT_PROJECTION_EFFECT"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-parent", required=True)
    parser.add_argument("--archive-parent", required=True)
    args = parser.parse_args()
    evidence_parent, archive_parent = Path(args.evidence_parent).resolve(), Path(args.archive_parent).resolve()
    config, projection = load(HERE / "CONFIG.json"), load(HERE / "PROJECTION.json")
    result_root = HERE / "results"
    if result_root.exists() and any(path.is_file() for path in result_root.rglob("*")):
        raise RuntimeError("RESULTS_ALREADY_EXIST")
    rows, archives, traces, headroom = [], [], [], []
    for slot in config["execution_order"]:
        evidence = evidence_parent / f"{slot['id']}-EVIDENCE"
        summary = evidence / "summary.json"
        row = load(summary)
        if row["id"] != slot["id"] or row["host_or_adapter_defect"]:
            raise RuntimeError("UNINTERPRETABLE_SLOT:" + slot["id"])
        trace = BASE.trace_slot(evidence, row)
        traces.append(trace); rows.append(row)
        first = row["first_accepted_edit"]
        delivered = sum(bool(edit["automatic_check"] and edit["automatic_check"]["delivered_to_next_model_request"])
                        for edit in trace["accepted_edit_trace"])
        headroom.append({"slot": row["id"], "task": row["task"], "condition": row["condition"],
            "first_accepted_edit_ordinal": first["request_ordinal"] if first else None,
            "requests_remaining_after_first_edit": config["limits"]["max_generation_requests"] - first["request_ordinal"] if first else None,
            "token_headroom_after_first_edit_dispatch": config["limits"]["total_token_budget"] - first["actual_tokens_before_dispatch"] if first else None,
            "post_edit_model_turns": row["metrics"]["generation_requests"] - first["request_ordinal"] if first else 0,
            "automatic_checks": row["metrics"]["automatic_post_edit_checks"],
            "automatic_check_results_delivered_to_a_next_request": delivered,
            "subsequent_accepted_repair_edits": max(0, row["metrics"]["accepted_edits"] - 1),
            "first_check_valid_revision_edit_ordinal": check_valid(trace),
            "model_directed_checks": row["metrics"]["checks"], "model_directed_tests": row["metrics"]["tests"],
            "final_check": row["final_check"], "task_correctness": row["final_task_correctness"],
            "B1_B11": row["B1_B11"], "C1_C11": row["C1_C11"]})
        destination = result_root / row["id"]; destination.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(summary, destination / "RESULT.json")
        archive = archive_parent / f"{row['id']}-EXECUTION.zip"
        if archive.exists(): raise RuntimeError("ARCHIVE_ALREADY_EXISTS:" + str(archive))
        files = sorted(path for path in evidence.rglob("*") if path.is_file())
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as handle:
            for path in files:
                info = zipfile.ZipInfo((Path("evidence") / path.relative_to(evidence)).as_posix(), (1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                with path.open("rb") as source, handle.open(info, "w") as target: shutil.copyfileobj(source, target)
        manifest = {"schema": "alva.cl-mech-03.raw-archive-manifest.v1", "slot": row["id"],
                    "archive_file": archive.name, "local_path": archive.as_posix(), "sha256": sha(archive),
                    "bytes": archive.stat().st_size, "entries": len(files), "summary_sha256": sha(summary)}
        save(destination / "RAW-ARCHIVE-MANIFEST.json", manifest); archives.append(manifest)
    by = {(row["task"], row["condition"]): row for row in rows}
    pairs = []
    for task in ("W02-1", "W02-2", "W02-3"):
        c0, c1 = by[(task, "C0")], by[(task, "C1")]
        f0, f1 = c0["first_accepted_edit"], c1["first_accepted_edit"]
        earlier = bool(f1) and (not f0 or (f1["request_ordinal"] < f0["request_ordinal"] and
                                          f1["actual_tokens_before_request"] < f0["actual_tokens_before_request"]))
        pairs.append({"task": task, "paired_earlier_action": earlier, "C0": c0, "C1": c1,
                      "delta_first_edit_ordinal_C1_minus_C0": f1["request_ordinal"] - f0["request_ordinal"] if f0 and f1 else None,
                      "delta_pre_edit_provider_tokens_C1_minus_C0": f1["actual_tokens_before_request"] - f0["actual_tokens_before_request"] if f0 and f1 else None,
                      "delta_pre_edit_unique_source_bytes_C1_minus_C0": f1["pre_edit_unique_source_bytes"] - f0["pre_edit_unique_source_bytes"] if f0 and f1 else None,
                      "delta_relevant_slice_coverage_C1_minus_C0": f1["pre_edit_relevant_slice_coverage"] - f0["pre_edit_relevant_slice_coverage"] if f0 and f1 else None})
    classification = classify(pairs)
    projection_cost = {"outline_utf8_bytes": projection["outline_utf8_bytes"],
        "outline_provider_tokens": projection["outline_provider_tokens"],
        "per_run": [{"slot": row["id"], "condition": row["condition"],
                     "repeated_outline_utf8_bytes": projection["outline_utf8_bytes"] * row["metrics"]["generation_requests"] if row["condition"] == "C1" else 0,
                     "repeated_outline_provider_token_footprint": projection["outline_provider_tokens"] * row["metrics"]["generation_requests"] if row["condition"] == "C1" else 0,
                     "cached_input_not_deducted": True} for row in rows]}
    metrics = ("generation_requests", "input_token_counter_external_calls", "tool_calls", "reads", "searches", "edit_attempts",
               "accepted_edits", "rejected_edits", "checks", "tests", "invalid_tools", "host_adapter_defects",
               "actual_input_tokens", "actual_cached_input_tokens", "actual_output_tokens", "actual_total_tokens",
               "automatic_post_edit_checks", "automatic_post_edit_check_response_bytes", "automatic_post_edit_check_diagnostic_bytes")
    totals = {name: sum(row["metrics"][name] for row in rows) for name in metrics}
    save(result_root / "ACTION-TIMING.json", {"schema": "alva.cl-mech-03.action-timing.v1", "pairs": pairs})
    save(result_root / "REPAIR-HEADROOM.json", {"schema": "alva.cl-mech-03.repair-headroom.v1", "runs": headroom})
    save(result_root / "RESULTS.json", {"schema": "alva.cl-mech-03.results.v1", "status": "CLOSED_COMPLETE",
        "classification": classification, "significance_test": False, "slots_completed": 6, "pairs": pairs,
        "projection_cost": projection_cost, "provider_usage": totals, "raw_archives": archives,
        "automatic_retries": 0, "replacement_runs": 0, "extra_runs": 0})
    lines = ["# CL-MECH-03 — Compact Actionable Projection Study", "", f"Disposition: `{classification}`.", "",
        "| Task | Condition | First edit | Pre-edit tokens | Unique source bytes | Relevant coverage | Requests left | Token headroom | First valid edit | Final check | Task | B/C |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|"]
    hr = {item["slot"]: item for item in headroom}
    for row in rows:
        f, h = row["first_accepted_edit"], hr[row["id"]]
        lines.append(f"| {row['task']} | {row['condition']} | {f['request_ordinal']} | {f['actual_tokens_before_request']:,} | {f['pre_edit_unique_source_bytes']:,} | {f['pre_edit_relevant_slice_coverage']:.3f} | {h['requests_remaining_after_first_edit']} | {h['token_headroom_after_first_edit_dispatch']:,} | {h['first_check_valid_revision_edit_ordinal'] or 'n/a'} | {row['final_check']} | {row['final_task_correctness']} | {row['B1_B11']}/{row['C1_C11']} |")
    lines += ["", "C1 was paired-earlier on W02-1 and W02-3 under the frozen joint ordinal-and-provider-token rule. W02-2 had the same first-edit ordinal and higher pre-edit token consumption under C1.", "",
        "W02-1 C1 reached compiler, task, and B/C PASS. W02-3 C1 reached compiler and B/C PASS but failed the behavioral task; compiler closure is not treated as behavioral correctness. W02-2 remained compile-failing in both conditions.", "",
        f"The exact outline costs {projection['outline_utf8_bytes']:,} bytes and {projection['outline_provider_tokens']:,} provider-counted tokens per uncached delivery footprint. Cached input is retained in all provider totals.", "",
        "This is ALVA-only developmental evidence. No significance test, Python comparison, language change, or replication was performed.", ""]
    (result_root / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"classification": classification, "provider_usage": totals,
                      "archive_sha256": {item["slot"]: item["sha256"] for item in archives}}, indent=2))


if __name__ == "__main__": main()
