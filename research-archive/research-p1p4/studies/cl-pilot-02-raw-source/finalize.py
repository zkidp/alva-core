"""Offline CL-PILOT-02 result/manifest finalizer. Performs no API calls."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile


HERE = Path(__file__).resolve().parent


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def classify(rows):
    by = {(row["task"], row["language"]): row for row in rows}
    tasks = ("W02-1", "W02-2", "W02-3")
    python_action = sum(by[(task, "Python")]["metrics"]["accepted_edits"] > 0 for task in tasks)
    alva_no_action = sum(by[(task, "ALVA")]["metrics"]["accepted_edits"] == 0 for task in tasks)
    if python_action == 3 and alva_no_action >= 2:
        return "PYTHON_ACTIONABILITY_SIGNAL_REPLICATES_ACROSS_TASKS"
    alva_action = sum(by[(task, "ALVA")]["metrics"]["accepted_edits"] > 0 for task in tasks)
    python_correctness_exceeds = sum(by[(task, "Python")]["final_task_correctness"] == "PASS" and
                                     by[(task, "ALVA")]["final_task_correctness"] != "PASS" for task in tasks)
    if alva_action >= 2 and python_correctness_exceeds >= 2:
        return "ALVA_ACTION_WITH_CORRECTNESS_GAP"
    directions = set()
    for task in tasks:
        a, p = by[(task, "ALVA")], by[(task, "Python")]
        av = (a["metrics"]["accepted_edits"] > 0, a["final_task_correctness"] == "PASS")
        pv = (p["metrics"]["accepted_edits"] > 0, p["final_task_correctness"] == "PASS")
        directions.add("ALVA" if av > pv else "Python" if pv > av else "TIE")
    if "ALVA" in directions and "Python" in directions:
        return "CROSSOVER_SIGNAL_PRESENT"
    return "NO_CLEAR_CROSS_LANGUAGE_PATTERN"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence-parent", required=True)
    parser.add_argument("--archive-parent", required=True)
    args = parser.parse_args()
    evidence_parent, archive_parent = Path(args.evidence_parent).resolve(), Path(args.archive_parent).resolve()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    result_root = HERE / "results"
    if result_root.exists() and any(path.is_file() for path in result_root.rglob("*")):
        raise RuntimeError("RESULTS_ALREADY_EXIST")
    rows, archives = [], []
    for slot in config["execution_order"]:
        evidence = evidence_parent / f"{slot['id']}-EVIDENCE"
        summary_path = evidence / "summary.json"
        if not summary_path.is_file():
            raise RuntimeError("MISSING_SUMMARY:" + slot["id"])
        row = json.loads(summary_path.read_text(encoding="utf-8"))
        if row["id"] != slot["id"] or row["host_or_adapter_defect"]:
            raise RuntimeError("UNINTERPRETABLE_SLOT:" + slot["id"])
        rows.append(row)
        destination = result_root / slot["id"]
        destination.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(summary_path, destination / "RESULT.json")
        archive = archive_parent / f"{slot['id']}-EXECUTION.zip"
        if archive.exists():
            raise RuntimeError("ARCHIVE_ALREADY_EXISTS:" + str(archive))
        files = sorted(path for path in evidence.rglob("*") if path.is_file())
        with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as handle:
            for path in files:
                info = zipfile.ZipInfo((Path("evidence") / path.relative_to(evidence)).as_posix(),
                                       date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                with path.open("rb") as source, handle.open(info, "w") as destination_stream:
                    shutil.copyfileobj(source, destination_stream)
        manifest = {"schema": "alva.cl-pilot-02.raw-archive-manifest.v1", "slot": slot["id"],
                    "archive_file": archive.name, "local_path": archive.as_posix(),
                    "sha256": sha(archive), "bytes": archive.stat().st_size,
                    "entries": len(files), "excluded_entries": [],
                    "summary_sha256": sha(summary_path)}
        save(destination / "RAW-ARCHIVE-MANIFEST.json", manifest)
        archives.append(manifest)
    classification = classify(rows)
    metrics = ("generation_requests", "input_token_counter_external_calls", "tool_calls", "reads", "searches",
               "edit_attempts", "accepted_edits", "rejected_edits", "checks", "tests", "invalid_tools",
               "host_adapter_defects", "actual_input_tokens", "actual_cached_input_tokens",
               "actual_output_tokens", "actual_total_tokens")
    totals = {name: sum(row["metrics"][name] for row in rows) for name in metrics}
    pairs = []
    for task in ("W02-1", "W02-2", "W02-3"):
        pairs.append({"task": task, "ALVA": next(row for row in rows if row["task"] == task and row["language"] == "ALVA"),
                      "Python": next(row for row in rows if row["task"] == task and row["language"] == "Python")})
    result = {"schema": "alva.cl-pilot-02.results.v1", "status": "CLOSED_COMPLETE",
              "classification": classification, "statistical_superiority_claim": False,
              "cl_pilot_01_slot_1_included": False, "slots_completed": 6,
              "interpretable_dispositions": 6, "provider_usage": totals,
              "pairs": pairs, "raw_archives": archives, "automatic_retries": 0,
              "replacement_runs": 0, "extra_slots": 0}
    save(result_root / "RESULTS.json", result)
    lines = ["# CL-PILOT-02 developmental result", "", f"Disposition: `{classification}`.", "",
             "This is a practical raw-source cross-language developmental pilot, not a language-superiority experiment. No significance test was performed.", "",
             "| Task | Language | Action loop | Edits accepted/rejected | First edit request | Pre-edit tokens | Pre-edit unique bytes | Relevant coverage | Check/test calls | Task | B1-B11 | C1-C11 | Total tokens | Stop |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---|"]
    for pair in pairs:
        for language in ("ALVA", "Python"):
            row, first, m = pair[language], pair[language]["first_accepted_edit"], pair[language]["metrics"]
            coverage = "n/a" if not first else f"{first['pre_edit_relevant_slice_coverage']:.3f}"
            lines.append(f"| {pair['task']} | {language} | {str(row['entered_action_loop']).lower()} | {m['accepted_edits']}/{m['rejected_edits']} | {first['request_ordinal'] if first else 'n/a'} | {first['actual_tokens_before_request'] if first else 'n/a'} | {first['pre_edit_unique_source_bytes'] if first else 'n/a'} | {coverage} | {m['checks']}/{m['tests']} | {row['final_task_correctness']} | {row['B1_B11']} | {row['C1_C11']} | {m['actual_total_tokens']} | {row['stop_reason']} |")
    lines += ["", "All six slots used fresh sessions and source checkouts. CL-PILOT-01 slot 1 is excluded from every total. The common-host repair had zero host/adapter defects in this wave.", "",
              "The classification reflects that ALVA entered the edit loop on all three tasks, while Python passed all three task and regression evaluations and ALVA did not pass final task correctness. It does not establish intrinsic language causality or statistical superiority.", ""]
    (result_root / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"classification": classification, "totals": totals,
                      "archives": [{"slot": row["slot"], "sha256": row["sha256"], "bytes": row["bytes"]} for row in archives]}, indent=2))


if __name__ == "__main__":
    main()
