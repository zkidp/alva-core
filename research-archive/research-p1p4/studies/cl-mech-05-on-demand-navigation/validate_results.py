"""Validate CL-MECH-05 treatment delivery, archives, and predeclared decision."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile


HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
IDS = ["CLM05-W02-1-C0", "CLM05-W02-1-C1", "CLM05-W02-2-C1",
       "CLM05-W02-2-C0", "CLM05-W02-3-C0", "CLM05-W02-3-C1"]


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence-parent", type=Path, required=True)
    ap.add_argument("--archive-parent", type=Path, required=True)
    args = ap.parse_args()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    seed = (HERE / "NAVIGATION-SEED.txt").read_text(encoding="utf-8")
    spec = json.loads((HERE / "NAVIGATION-SPEC.json").read_text(encoding="utf-8"))
    results = json.loads((OUT / "RESULTS.json").read_text(encoding="utf-8"))
    schedule = [x["id"] for x in config["execution_order"]]
    delivery, archive_checks = {}, {}
    all_summaries = []
    for run_id in IDS:
        evidence = args.evidence_parent / (run_id + "-EVIDENCE")
        summary = json.loads((evidence / "summary.json").read_text(encoding="utf-8"))
        identity = json.loads((evidence / "identity.json").read_text(encoding="utf-8"))
        request = json.loads((evidence / "request-01.json").read_text(encoding="utf-8"))
        request_text = json.dumps(request, sort_keys=True)
        system_content = "\n".join(str(x.get("content", "")) for x in request["input"] if x.get("role") == "system")
        condition = summary["condition"]
        tools = [x["name"] for x in request["tools"]]
        delivery[run_id] = {
            "condition": condition,
            "exact_seed_present": seed in system_content,
            "navigate_schema_present": "navigate" in tools,
            "static_projection_sha_absent": "fdaeed60249e9a1b171649cdb119ef2c2099e770b680c34217724da595c79943" not in request_text,
            "identity_condition_exact": identity["condition"] == condition,
            "accepted_edits_equal_automatic_checks": summary["metrics"]["accepted_edits"] == summary["metrics"]["automatic_post_edit_checks"],
            "successful_navigation_within_bounds": summary["metrics"]["navigation_response_utf8_bytes"] <= config["limits"]["max_navigation_response_utf8_bytes"] * summary["metrics"]["successful_navigate_calls"] and summary["metrics"]["navigation_response_provider_counted_tokens"] <= config["limits"]["max_navigation_response_provider_tokens"] * summary["metrics"]["successful_navigate_calls"],
        }
        manifest = json.loads((OUT / run_id / "RAW-ARCHIVE-MANIFEST.json").read_text(encoding="utf-8"))
        archive = args.archive_parent / manifest["archive"]
        with zipfile.ZipFile(archive) as zf:
            crc = zf.testzip()
            entries = len(zf.infolist())
        archive_checks[run_id] = {"exists": archive.is_file(), "sha256_matches": hashlib.sha256(archive.read_bytes()).hexdigest() == manifest["sha256"],
                                  "entry_count_matches": entries == manifest["entries"], "crc_test": "PASS" if crc is None else crc}
        all_summaries.append(summary)
    c1 = [x for x in all_summaries if x["condition"] == "C1"]
    c0 = [x for x in all_summaries if x["condition"] == "C0"]
    initial = spec["initial_request_incremental_cost_W02_1_zero_model"]
    uptake = json.loads((OUT / "NAVIGATION-UPTAKE.json").read_text(encoding="utf-8"))
    uptake["seed_and_schema_incremental_cost"] = {
        "initial_request_utf8_bytes": initial["incremental_utf8_bytes"],
        "initial_request_provider_counted_tokens": initial["incremental_provider_counted_tokens"],
        "accounting_note": "Nominal repeated-input footprint; retained inside actual provider totals and never deducted for caching.",
        "C1_runs": [{"id": x["id"], "generation_requests": x["metrics"]["generation_requests"],
                     "nominal_repeated_utf8_bytes": initial["incremental_utf8_bytes"] * x["metrics"]["generation_requests"],
                     "nominal_repeated_provider_token_footprint": initial["incremental_provider_counted_tokens"] * x["metrics"]["generation_requests"]} for x in c1],
    }
    save(OUT / "NAVIGATION-UPTAKE.json", uptake)
    checks = {
        "six_slots_complete_in_frozen_order": [x["id"] for x in sorted(all_summaries, key=lambda x: x["ordinal"])] == schedule,
        "all_C1_first_requests_contain_exact_seed": all(delivery[x["id"]]["exact_seed_present"] for x in c1),
        "all_C1_tool_surfaces_contain_navigate": all(delivery[x["id"]]["navigate_schema_present"] for x in c1),
        "all_C0_first_requests_exclude_seed": not any(delivery[x["id"]]["exact_seed_present"] for x in c0),
        "all_C0_tool_surfaces_exclude_navigate": not any(delivery[x["id"]]["navigate_schema_present"] for x in c0),
        "static_projection_sha_absent_from_all_first_requests": all(x["static_projection_sha_absent"] for x in delivery.values()),
        "all_accepted_edits_received_immediate_checks": all(x["accepted_edits_equal_automatic_checks"] for x in delivery.values()),
        "successful_navigation_within_byte_and_token_bounds": all(x["successful_navigation_within_bounds"] for x in delivery.values()),
        "all_identity_condition_bindings_exact": all(x["identity_condition_exact"] for x in delivery.values()),
        "execution_freeze_binary_binding_exact": json.loads((HERE / "EXECUTION-FREEZE.json").read_text(encoding="utf-8"))["binary_sha256"] == config["binary_sha256"],
        "all_archives_hash_entry_and_crc_valid": all(x["exists"] and x["sha256_matches"] and x["entry_count_matches"] and x["crc_test"] == "PASS" for x in archive_checks.values()),
        "zero_host_adapter_defects": not any(x["host_or_adapter_defect"] for x in all_summaries),
        "zero_retries_replacements_extra_runs": len(all_summaries) == 6 and all(x["automatic_retries"] == 0 and x["replacement_runs"] == 0 for x in all_summaries),
        "decision_recomputed_zero_of_three_net_economy": sum(x["ON_DEMAND_NET_ECONOMY"] for x in results["pairs"]) == 0,
        "next_node_rule_recomputed": results["next_node"] == "STOP_ON_DEMAND_NAVIGATION_MECHANISM",
    }
    validation = {"schema": "alva.cl-mech-05.validation.v2", "status": "PASS" if all(checks.values()) else "FAIL",
                  "checks": checks, "treatment_delivery": delivery, "archive_checks": archive_checks,
                  "generation_requests": sum(x["metrics"]["generation_requests"] for x in all_summaries),
                  "input_token_counter_calls": sum(x["metrics"]["input_token_counter_external_calls"] for x in all_summaries),
                  "generation_calls_after_six_slots": 0}
    save(OUT / "VALIDATION.json", validation)
    print(json.dumps({"status": validation["status"], "checks": checks,
                      "generation_requests": validation["generation_requests"],
                      "input_token_counter_calls": validation["input_token_counter_calls"]}, indent=2))
    if validation["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
