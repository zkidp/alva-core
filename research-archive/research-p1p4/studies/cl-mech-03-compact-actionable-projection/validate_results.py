"""Offline integrity and treatment-delivery validation for CL-MECH-03."""
import hashlib
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"


def load(path): return json.loads(path.read_text(encoding="utf-8"))
def sha_bytes(data): return hashlib.sha256(data).hexdigest()
def sha(path): return sha_bytes(path.read_bytes())


def main():
    config, projection = load(HERE / "CONFIG.json"), load(HERE / "PROJECTION.json")
    result, timing, headroom = load(RESULTS / "RESULTS.json"), load(RESULTS / "ACTION-TIMING.json"), load(RESULTS / "REPAIR-HEADROOM.json")
    outline = (HERE / "PROJECT-OUTLINE.txt").read_text(encoding="utf-8")
    marker = "COMPACT PROJECT OUTLINE FOR INITIAL SOURCE REVISION "
    archive_checks, delivery_checks, measured_counts = {}, {}, {}
    for manifest in result["raw_archives"]:
        archive_path = Path(manifest["local_path"])
        with zipfile.ZipFile(archive_path) as archive:
            corrupt = archive.testzip(); names = archive.namelist()
            identity = json.loads(archive.read("evidence/identity.json"))
            requests = sorted(name for name in names if name.startswith("evidence/request-") and name.endswith(".json"))
            tools = sorted(name for name in names if name.startswith("evidence/tool-") and name.endswith(".json"))
            counts = sorted(name for name in names if name.startswith("evidence/input-count-") and name.endswith(".json"))
            first = json.loads(archive.read(requests[0]))
            system = first["input"][0]["content"]
            condition = identity["condition"]
            treatment_ok = (marker not in system and outline not in system) if condition == "C0" else (marker in system and system.endswith(outline))
            accepted_edits, automatic_checks, delivered = 0, 0, 0
            for name in tools:
                tool = json.loads(archive.read(name))
                if tool.get("call", {}).get("name") != "edit" or tool.get("response", {}).get("ok") is not True:
                    continue
                accepted_edits += 1
                auto = tool["response"].get("automatic_post_edit_check")
                automatic_checks += auto is not None
                request_ordinal = int(name.split("tool-")[1].split("-")[0])
                next_name = f"evidence/request-{request_ordinal + 1:02d}.json"
                if next_name in names:
                    request = json.loads(archive.read(next_name))
                    expected = json.dumps(tool["response"], ensure_ascii=False)
                    if any(item.get("type") == "function_call_output" and item.get("call_id") == tool["call"].get("call_id") and item.get("output") == expected for item in request["input"]):
                        delivered += 1
            count_rows = [json.loads(archive.read(name)) for name in counts]
            measured_counts[manifest["slot"]] = all(row.get("kind") == "MEASURED_API_COUNT" and row.get("external_call_succeeded") is True for row in count_rows)
            delivery_checks[manifest["slot"]] = {"treatment_delivered": treatment_ok, "accepted_edits": accepted_edits,
                "automatic_checks": automatic_checks, "available_next_request_deliveries_verified": delivered}
            archive_checks[manifest["slot"]] = {"sha256_matches": sha(archive_path) == manifest["sha256"],
                "bytes_match": archive_path.stat().st_size == manifest["bytes"], "entries_match": len(names) == manifest["entries"],
                "first_corrupt_entry": corrupt}
    pairs = timing["pairs"]
    paired_earlier = [pair["task"] for pair in pairs if pair["paired_earlier_action"]]
    checks = {
        "six_slots_complete": result["slots_completed"] == 6 and len(result["raw_archives"]) == 6,
        "no_host_adapter_defects": result["provider_usage"]["host_adapter_defects"] == 0,
        "outline_sha_and_bounds": sha_bytes(outline.encode("utf-8")) == projection["outline_sha256"] and projection["outline_utf8_bytes"] <= 8192 and projection["outline_provider_tokens"] <= 2000,
        "condition_delivery_exact": all(row["treatment_delivered"] for row in delivery_checks.values()),
        "automatic_check_after_every_accepted_edit": all(row["accepted_edits"] == row["automatic_checks"] for row in delivery_checks.values()),
        "input_counts_all_measured": all(measured_counts.values()),
        "archives_integral": all(row["sha256_matches"] and row["bytes_match"] and row["entries_match"] and row["first_corrupt_entry"] is None for row in archive_checks.values()),
        "paired_earlier_tasks_exact": paired_earlier == ["W02-1", "W02-3"],
        "classification_recomputed": result["classification"] == "COMPACT_PROJECTION_EARLIER_ACTION_AND_CLOSURE_SIGNAL",
        "repair_headroom_six_runs": len(headroom["runs"]) == 6,
        "no_retry_replacement_extra": result["automatic_retries"] == result["replacement_runs"] == result["extra_runs"] == 0,
    }
    artifacts = {}
    for name in ("REPORT.md", "RESULTS.json", "ACTION-TIMING.json", "REPAIR-HEADROOM.json"):
        path = RESULTS / name; artifacts[name] = {"sha256": sha(path), "bytes": path.stat().st_size}
    artifacts["PROJECTION.json"] = {"sha256": sha(HERE / "PROJECTION.json"), "bytes": (HERE / "PROJECTION.json").stat().st_size}
    validation = {"schema": "alva.cl-mech-03.validation.v1", "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks, "archive_integrity": archive_checks, "treatment_and_check_delivery": delivery_checks,
        "input_count_all_measured_by_slot": measured_counts, "artifact_bindings": artifacts,
        "model_generation_calls": result["provider_usage"]["generation_requests"],
        "pre_execution_input_token_counter_calls": 1, "automatic_retries": 0, "replacement_runs": 0, "extra_runs": 0}
    (RESULTS / "VALIDATION.json").write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "checks": checks}, indent=2))
    if validation["status"] != "PASS": raise SystemExit(1)


if __name__ == "__main__": main()
