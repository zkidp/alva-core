"""Offline integrity validation for the completed six-slot result."""
import hashlib
import json
from pathlib import Path
import zipfile


HERE = Path(__file__).resolve().parent


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    result = json.loads((HERE / "results/RESULTS.json").read_text(encoding="utf-8"))
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    expected = [slot["id"] for slot in config["execution_order"]]
    checks = {
        "six_slots_completed": result["slots_completed"] == result["interpretable_dispositions"] == 6,
        "classification_allowed": result["classification"] in {
            "PYTHON_ACTIONABILITY_SIGNAL_REPLICATES_ACROSS_TASKS", "CROSSOVER_SIGNAL_PRESENT",
            "NO_CLEAR_CROSS_LANGUAGE_PATTERN", "ALVA_ACTION_WITH_CORRECTNESS_GAP"},
        "no_superiority_claim": result["statistical_superiority_claim"] is False,
        "cl_pilot_01_excluded": result["cl_pilot_01_slot_1_included"] is False,
        "no_retry_replacement_extra": result["automatic_retries"] == result["replacement_runs"] == result["extra_slots"] == 0,
        "slot_ids_exact": [row["slot"] for row in result["raw_archives"]] == expected,
        "host_adapter_defects_zero": result["provider_usage"]["host_adapter_defects"] == 0,
    }
    archive_checks = {}
    for manifest in result["raw_archives"]:
        path = Path(manifest["local_path"])
        row = json.loads((HERE / "results" / manifest["slot"] / "RESULT.json").read_text(encoding="utf-8"))
        with zipfile.ZipFile(path) as archive:
            bad = archive.testzip()
            entries = len(archive.infolist())
        archive_checks[manifest["slot"]] = {
            "archive_exists": path.is_file(), "archive_sha256": sha(path) == manifest["sha256"],
            "archive_bytes": path.stat().st_size == manifest["bytes"],
            "archive_entries": entries == manifest["entries"], "zip_integrity": bad is None,
            "result_id": row["id"] == manifest["slot"], "interpretable": row["host_or_adapter_defect"] is False,
        }
    checks["all_archive_checks"] = all(all(values.values()) for values in archive_checks.values())
    validation = {"schema": "alva.cl-pilot-02.result-validation.v1",
                  "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
                  "archives": archive_checks, "model_generation_calls": 0,
                  "input_token_counter_calls": 0}
    (HERE / "results/VALIDATION.json").write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(validation, indent=2))
    if validation["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
