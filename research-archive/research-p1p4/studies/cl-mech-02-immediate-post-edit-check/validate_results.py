"""Offline integrity validation for CL-MECH-02 derived results and private archives."""
import hashlib
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    result = load(RESULTS / "RESULTS.json")
    trace = load(RESULTS / "POST-EDIT-CHECK-TRACE.json")
    behavior = load(RESULTS / "W02-3-BEHAVIOR.json")
    runs = result["runs"]
    manifests = [load(RESULTS / run["id"] / "RAW-ARCHIVE-MANIFEST.json") for run in runs]
    archive_integrity = {}
    for manifest in manifests:
        archive = Path(manifest["local_path"])
        with zipfile.ZipFile(archive) as handle:
            corrupt = handle.testzip()
            entries = len(handle.infolist())
        archive_integrity[manifest["slot"]] = {
            "exists": archive.is_file(), "sha256_matches": sha(archive) == manifest["sha256"],
            "bytes_match": archive.stat().st_size == manifest["bytes"],
            "entries_match": entries == manifest["entries"], "first_corrupt_entry": corrupt,
        }
    trace_by = {row["slot"]: row for row in trace["runs"]}
    checks = {
        "six_slots_complete": len(runs) == 6,
        "all_slot_ids_unique": len({run["id"] for run in runs}) == 6,
        "all_slots_interpretable": all(not run["host_or_adapter_defect"] for run in runs),
        "all_entered_action_loop": all(run["entered_action_loop"] for run in runs),
        "all_slots_fresh_revision_binding": all(run["initial_revision"] != run["final_revision"] for run in runs),
        "c0_has_zero_automatic_checks": all(run["metrics"]["automatic_post_edit_checks"] == 0 for run in runs if run["condition"] == "C0"),
        "c1_checks_exactly_accepted_edits": all(run["metrics"]["automatic_post_edit_checks"] == run["metrics"]["accepted_edits"] for run in runs if run["condition"] == "C1"),
        "all_available_next_request_deliveries_verified": all(
            edit["automatic_check"]["delivered_to_next_model_request"]
            for run in runs for edit in trace_by[run["id"]]["accepted_edit_trace"]
            if edit["automatic_check"] and edit["request_ordinal"] < run["metrics"]["generation_requests"]),
        "all_archives_integral": all(row["exists"] and row["sha256_matches"] and row["bytes_match"] and row["entries_match"] and row["first_corrupt_entry"] is None for row in archive_integrity.values()),
        "w02_3_reported_as_behavioral_control": len(behavior["runs"]) == 2 and all(row["behavioral_subcases"] == "NOT_EXECUTABLE_COMPILE_FAIL" for row in behavior["runs"]),
        "classification_allowed": result["classification"] in {
            "CHECK_DELIVERY_IMPROVES_CONSTRUCTION_CLOSURE",
            "CHECK_DELIVERY_INSUFFICIENT_LATE_ACTION_DOMINATES",
            "CHECK_DELIVERY_NO_CONSTRUCTION_SIGNAL", "MIXED_CHECK_DELIVERY_EFFECT"},
        "no_retry_replacement_extra": result["automatic_retries"] == result["replacement_runs"] == result["extra_runs"] == 0,
    }
    artifacts = {}
    for path in [RESULTS / "RESULTS.json", RESULTS / "REPORT.md", RESULTS / "POST-EDIT-CHECK-TRACE.json", RESULTS / "W02-3-BEHAVIOR.json"]:
        artifacts[path.name] = {"sha256": sha(path), "bytes": path.stat().st_size}
    validation = {"schema": "alva.cl-mech-02.validation.v2", "status": "PASS" if all(checks.values()) else "FAIL",
                  "checks": checks, "archive_integrity": archive_integrity, "artifact_bindings": artifacts,
                  "model_generation_calls": result["provider_usage"]["generation_requests"],
                  "zero_model_qualification_generation_calls": 0,
                  "automatic_retries": 0, "replacement_runs": 0, "extra_runs": 0}
    (RESULTS / "VALIDATION.json").write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "checks": checks}, indent=2))
    if validation["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
