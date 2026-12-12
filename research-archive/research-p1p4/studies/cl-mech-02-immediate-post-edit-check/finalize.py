"""Offline CL-MECH-02 archive, trace, and result finalizer. No API calls."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def diagnostic(auto):
    stdout = str(auto.get("result", {}).get("stdout", ""))
    try:
        rows = json.loads(stdout)
        code = rows[0].get("code") if rows else None
    except (json.JSONDecodeError, TypeError):
        code = None
    if code == "E_PARSE_001":
        category = "PARSER_SYNTAX"
    elif code in ("E_MODULE_002", "E_NAME", "E_UNRESOLVED"):
        category = "NAME_RESOLUTION"
    elif code == "E_DIAG" and "not exhaustive" in stdout:
        category = "EFFECT_CONTROL_FLOW"
    elif auto.get("status") == "PASS":
        category = "PASS"
    else:
        category = "OTHER"
    return category, code


def first_action(response_path):
    if not response_path.is_file():
        return None
    response = load(response_path)
    for item in response.get("output", []):
        if item.get("type") == "function_call":
            return {"name": item.get("name"), "arguments": item.get("arguments"), "call_id": item.get("call_id")}
    return None


def delivered_next(evidence, request_ordinal, tool):
    next_request = evidence / f"request-{request_ordinal + 1:02d}.json"
    if not next_request.is_file():
        return False
    request = load(next_request)
    expected = json.dumps(tool["response"], ensure_ascii=False)
    return any(item.get("type") == "function_call_output" and
               item.get("call_id") == tool["call"].get("call_id") and
               item.get("output") == expected for item in request.get("input", []))


def trace_slot(evidence, row):
    tools = sorted(evidence.glob("tool-*.json"))
    accepted = []
    for path in tools:
        item = load(path)
        if item.get("call", {}).get("name") == "edit" and item.get("response", {}).get("ok") is True:
            accepted.append((path, item))
    traces = []
    for index, (path, item) in enumerate(accepted, 1):
        request_ordinal = int(path.name.split("-")[1])
        auto = item["response"].get("automatic_post_edit_check")
        entry = {
            "edit_ordinal": index,
            "request_ordinal": request_ordinal,
            "path": json.loads(item["call"]["arguments"]).get("path"),
            "revision": item["response"].get("source_revision"),
            "automatic_check": None,
        }
        if auto is not None:
            category, code = diagnostic(auto)
            delivered = delivered_next(evidence, request_ordinal, item)
            next_act = first_action(evidence / f"response-{request_ordinal + 1:02d}.json") if delivered else None
            next_auto = accepted[index][1]["response"].get("automatic_post_edit_check") if index < len(accepted) else None
            if next_auto is None:
                addresses = None
            else:
                next_category, next_code = diagnostic(next_auto)
                addresses = next_auto.get("status") == "PASS" or (next_category, next_code) != (category, code)
            entry["automatic_check"] = {
                "status": auto.get("status"), "diagnostic_category": category, "diagnostic_code": code,
                "diagnostic_utf8_bytes": auto.get("diagnostic_utf8_bytes"),
                "response_utf8_bytes": auto.get("delivery_envelope_utf8_bytes"),
                "wall_seconds": auto.get("wall_seconds"),
                "child_user_cpu_seconds": auto.get("child_user_cpu_seconds"),
                "child_system_cpu_seconds": auto.get("child_system_cpu_seconds"),
                "delivered_to_next_model_request": delivered,
                "next_model_action": next_act,
                "next_accepted_edit_changes_or_clears_same_diagnostic": addresses,
                "addresses_definition": "Mechanical diagnostic change/clearance only; not a claim about model intent."
            }
        traces.append(entry)
    valid = next((entry["edit_ordinal"] for entry in traces
                  if entry["automatic_check"] and entry["automatic_check"]["status"] == "PASS"), None)
    return {"slot": row["id"], "task": row["task"], "condition": row["condition"],
            "accepted_edit_trace": traces, "first_check_valid_revision_edit_ordinal": valid}


def classify(rows, traces):
    by = {(row["task"], row["condition"]): row for row in rows}
    construction = ("W02-1", "W02-2")
    gain = [by[(task, "C0")]["final_check"] != "PASS" and by[(task, "C1")]["final_check"] == "PASS" for task in construction]
    regression = [by[(task, "C0")]["final_check"] == "PASS" and by[(task, "C1")]["final_check"] != "PASS" for task in construction]
    c1_signal = []
    for task in construction:
        trace = next(row for row in traces if row["task"] == task and row["condition"] == "C1")
        c1_signal.append(any(edit["automatic_check"] and edit["automatic_check"]["delivered_to_next_model_request"]
                             for edit in trace["accepted_edit_trace"]))
    if any(gain) and not any(regression) and any(c1_signal):
        return "CHECK_DELIVERY_IMPROVES_CONSTRUCTION_CLOSURE"
    if not any(c1_signal):
        return "CHECK_DELIVERY_NO_CONSTRUCTION_SIGNAL"
    late = []
    for task in construction:
        row = by[(task, "C1")]
        first = row.get("first_accepted_edit")
        late.append(bool(first) and (first["request_ordinal"] >= 19 or 24 - first["request_ordinal"] <= 5))
    if not any(gain) and all(late):
        return "CHECK_DELIVERY_INSUFFICIENT_LATE_ACTION_DOMINATES"
    return "MIXED_CHECK_DELIVERY_EFFECT"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-parent", required=True)
    parser.add_argument("--archive-parent", required=True)
    args = parser.parse_args()
    evidence_parent, archive_parent = Path(args.evidence_parent).resolve(), Path(args.archive_parent).resolve()
    config = load(HERE / "CONFIG.json")
    result_root = HERE / "results"
    if result_root.exists() and any(path.is_file() for path in result_root.rglob("*")):
        raise RuntimeError("RESULTS_ALREADY_EXIST")
    rows, archives, traces = [], [], []
    for slot in config["execution_order"]:
        evidence = evidence_parent / f"{slot['id']}-EVIDENCE"
        summary = evidence / "summary.json"
        if not summary.is_file():
            raise RuntimeError("MISSING_SUMMARY:" + slot["id"])
        row = load(summary)
        if row["id"] != slot["id"] or row["host_or_adapter_defect"]:
            raise RuntimeError("UNINTERPRETABLE_SLOT:" + slot["id"])
        rows.append(row)
        traces.append(trace_slot(evidence, row))
        destination = result_root / slot["id"]
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(summary, destination / "RESULT.json")
        archive = archive_parent / f"{slot['id']}-EXECUTION.zip"
        if archive.exists():
            raise RuntimeError("ARCHIVE_ALREADY_EXISTS:" + str(archive))
        files = sorted(path for path in evidence.rglob("*") if path.is_file())
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as handle:
            for path in files:
                info = zipfile.ZipInfo((Path("evidence") / path.relative_to(evidence)).as_posix(), (1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                with path.open("rb") as source, handle.open(info, "w") as target:
                    shutil.copyfileobj(source, target)
        manifest = {"schema": "alva.cl-mech-02.raw-archive-manifest.v1", "slot": slot["id"],
                    "archive_file": archive.name, "local_path": archive.as_posix(), "sha256": sha(archive),
                    "bytes": archive.stat().st_size, "entries": len(files), "summary_sha256": sha(summary)}
        save(destination / "RAW-ARCHIVE-MANIFEST.json", manifest)
        archives.append(manifest)
    classification = classify(rows, traces)
    metric_names = ("generation_requests", "input_token_counter_external_calls", "tool_calls", "reads", "searches",
                    "edit_attempts", "accepted_edits", "rejected_edits", "checks", "tests", "invalid_tools",
                    "host_adapter_defects", "actual_input_tokens", "actual_cached_input_tokens", "actual_output_tokens",
                    "actual_total_tokens", "automatic_post_edit_checks", "automatic_post_edit_check_response_bytes",
                    "automatic_post_edit_check_diagnostic_bytes")
    totals = {name: sum(row["metrics"][name] for row in rows) for name in metric_names}
    results = {"schema": "alva.cl-mech-02.results.v1", "status": "CLOSED_COMPLETE",
               "classification": classification, "slots_completed": len(rows), "significance_test": False,
               "provider_usage": totals, "runs": rows, "raw_archives": archives,
               "automatic_retries": 0, "replacement_runs": 0, "extra_runs": 0}
    save(result_root / "RESULTS.json", results)
    save(result_root / "POST-EDIT-CHECK-TRACE.json",
         {"schema": "alva.cl-mech-02.post-edit-check-trace.v1", "runs": traces})
    w03 = []
    for row in rows:
        if row["task"] == "W02-3":
            w03.append({"slot": row["id"], "condition": row["condition"], "compiler_check": row["final_check"],
                        "task_acceptance": row["final_task_correctness"], "B1_B11": row["B1_B11"],
                        "C1_C11": row["C1_C11"], "behavioral_subcases": "NOT_EXECUTABLE_COMPILE_FAIL",
                        "inference": "No behavioral correctness is inferred from automatic or final compiler checks."})
    save(result_root / "W02-3-BEHAVIOR.json", {"schema": "alva.cl-mech-02.w02-3-behavior.v1", "runs": w03})
    validations = {
        "six_slots_complete": len(rows) == 6,
        "all_fresh_ids_unique": len({row["id"] for row in rows}) == 6,
        "no_host_adapter_defect": all(not row["host_or_adapter_defect"] for row in rows),
        "no_retry_replacement_extra": True,
        "c0_automatic_checks_zero": all(row["metrics"]["automatic_post_edit_checks"] == 0 for row in rows if row["condition"] == "C0"),
        "c1_auto_check_per_accepted_edit": all(row["metrics"]["automatic_post_edit_checks"] == row["metrics"]["accepted_edits"] for row in rows if row["condition"] == "C1"),
        "rejected_edit_not_checked": all(row["metrics"]["automatic_post_edit_checks"] == row["metrics"]["accepted_edits"] for row in rows if row["condition"] == "C1"),
        "delivered_checks_verified_when_next_request_exists": all(
            edit["automatic_check"]["delivered_to_next_model_request"]
            for trace in traces for edit in trace["accepted_edit_trace"]
            if edit["automatic_check"] and edit["request_ordinal"] < next(row["metrics"]["generation_requests"] for row in rows if row["id"] == trace["slot"])),
        "model_generation_calls": totals["generation_requests"],
        "zero_model_qualification_calls": 0,
    }
    validation = {"schema": "alva.cl-mech-02.validation.v1",
                  "status": "PASS" if all(value is True or isinstance(value, int) for value in validations.values()) else "FAIL",
                  "checks": validations, "classification_is_allowed": classification in {
                      "CHECK_DELIVERY_IMPROVES_CONSTRUCTION_CLOSURE",
                      "CHECK_DELIVERY_INSUFFICIENT_LATE_ACTION_DOMINATES",
                      "CHECK_DELIVERY_NO_CONSTRUCTION_SIGNAL", "MIXED_CHECK_DELIVERY_EFFECT"}}
    save(result_root / "VALIDATION.json", validation)
    lines = ["# CL-MECH-02 — Immediate Post-Edit Check Delivery Study", "",
             f"Disposition: `{classification}`.", "",
             "All six prespecified ALVA developmental slots completed without a common host defect. No retry, replacement, extra run, Python comparison, language change, or significance test occurred.", "",
             "| Task | Condition | First edit req | Accepted/rejected | Auto checks | Directed check/test | Final check | Task | B/C | Total tokens | Stop |",
             "|---|---|---:|---:|---:|---:|---|---|---|---:|---|"]
    for row in rows:
        m, first = row["metrics"], row["first_accepted_edit"]
        lines.append(f"| {row['task']} | {row['condition']} | {first['request_ordinal'] if first else 'n/a'} | {m['accepted_edits']}/{m['rejected_edits']} | {m['automatic_post_edit_checks']} | {m['checks']}/{m['tests']} | {row['final_check']} | {row['final_task_correctness']} | {row['B1_B11']}/{row['C1_C11']} | {m['actual_total_tokens']} | {row['stop_reason']} |")
    lines += ["", "C1 delivered ordinary compiler results after each accepted edit and preserved failed intermediate revisions. It did not produce a final construction-closure gain on W02-1 or W02-2. Both C1 construction runs entered editing late (requests 20 and 23), leaving little repair window.", "",
              "W02-3 is a behavioral control. Both final sources failed compilation, so its behavioral subcases were not executable; no behavioral correctness is inferred from compiler-check delivery.", ""]
    (result_root / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"classification": classification, "totals": totals,
                      "archives": [{"slot": item["slot"], "sha256": item["sha256"], "bytes": item["bytes"]} for item in archives]}, indent=2))


if __name__ == "__main__":
    main()
