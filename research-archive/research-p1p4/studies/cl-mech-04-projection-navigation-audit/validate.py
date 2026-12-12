"""Independent structural validation for frozen CL-MECH-04 outputs."""
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
REQUIRED = ["REPORT.md", "NAVIGATION-CURVES.json", "RELEVANT-ACCESS.json",
            "PAIRWISE-NAVIGATION.json", "PROJECTION-UPTAKE.json", "DISPLACEMENT.json", "VALIDATION.json"]


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def digest(name):
    return hashlib.sha256((HERE / name).read_bytes()).hexdigest()


def main():
    navigation = load("NAVIGATION-CURVES.json")
    access = load("RELEVANT-ACCESS.json")
    pairs = load("PAIRWISE-NAVIGATION.json")
    uptake = load("PROJECTION-UPTAKE.json")
    displacement = load("DISPLACEMENT.json")
    validation = load("VALIDATION.json")
    runs = navigation["runs"]
    all_pairs = pairs["discovery_pairs"] + pairs["replication_pairs"]
    checks = {
        "required_files": all((HERE / name).is_file() for name in REQUIRED),
        "run_partition": len(runs) == 18 and sum(r["study"] == "DISCOVERY" for r in runs) == 6 and sum(r["study"] == "REPLICATION" for r in runs) == 12,
        "pair_partition": len(pairs["discovery_pairs"]) == 3 and len(pairs["replication_pairs"]) == 6,
        "curve_ordinals_and_endpoint": all([p["request_ordinal"] for p in r["curve"]] == list(range(1, r["endpoint_request_ordinal"] + 1)) for r in runs),
        "curve_monotonic": all(all(a["cumulative_unique_source_bytes"] <= b["cumulative_unique_source_bytes"]
                                  and a["cumulative_duplicate_revisited_bytes"] <= b["cumulative_duplicate_revisited_bytes"]
                                  and a["relevant_slice_coverage"] <= b["relevant_slice_coverage"]
                                  for a, b in zip(r["curve"], r["curve"][1:])) for r in runs),
        "coverage_bounded": all(0 <= p["relevant_slice_coverage"] <= 1.000000000001 for r in runs for p in r["curve"]),
        "access_rows": len(access["runs"]) == 18,
        "uptake_rows": len(uptake["runs"]) == 9,
        "frozen_pair_counts": sum(p["paired_earlier_action"] for p in pairs["discovery_pairs"]) == 2 and sum(p["paired_earlier_action"] for p in pairs["replication_pairs"]) == 3,
        "displacement_count": sum(r["navigation_displacement_present"] for r in displacement["runs"]) == 4,
        "decision_exact": displacement["decision"] == "B_STOP_STATIC_PROJECTION_AND_DESIGN_ON_DEMAND_NAVIGATION",
        "zero_calls": validation["model_generation_calls"] == 0 and validation["input_token_counter_calls"] == 0,
        "producer_checks_pass": validation["status"] == "PASS" and all(validation["checks"].values()),
        "artifact_bindings": all(validation["artifact_bindings"][name]["sha256"] == digest(name)
                                 and validation["artifact_bindings"][name]["bytes"] == (HERE / name).stat().st_size
                                 for name in validation["artifact_bindings"]),
        "formal_sample_not_combined": pairs["formal_effect_sample"] is False and navigation["study_separation"]["combined_formal_effect_sample"] is False,
    }
    if not all(checks.values()):
        raise RuntimeError({key: value for key, value in checks.items() if not value})
    print(json.dumps({"status": "PASS", "checks": checks}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
