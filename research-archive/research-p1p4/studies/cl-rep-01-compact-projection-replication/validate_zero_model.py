"""Zero-generation validation of exact discovery binding and replication schedule."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module


RUNNER = load("clrep01_runner_validation", HERE / "run_slot.py")


def main():
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    outline = (HERE.parent / "cl-mech-03-compact-actionable-projection" / "PROJECT-OUTLINE.txt").read_bytes()
    marker = "COMPACT PROJECT OUTLINE FOR INITIAL SOURCE REVISION "
    c0 = RUNNER.namespace["model_system_content"]({"condition": "C0"}, "R0")
    c1 = RUNNER.namespace["model_system_content"]({"condition": "C1"}, "R0")
    schedule = config["execution_order"]
    pairs = {(row["repetition"], row["task"]): set() for row in schedule}
    for row in schedule: pairs[(row["repetition"], row["task"])].add(row["condition"])
    checks = {
        "discovery_closed_and_excluded": config["discovery"]["status"] == "DISCOVERY_CLOSED" and config["discovery"]["runs_in_replication_counts"] == 0,
        "projection_sha_exact": hashlib.sha256(outline).hexdigest() == config["projection"]["sha256"],
        "projection_bytes_exact": len(outline) == config["projection"]["utf8_bytes"] == 6462,
        "projection_provider_count_frozen": config["projection"]["provider_tokens"] == 1845,
        "c0_contains_no_projection": marker not in c0 and outline.decode("utf-8") not in c0,
        "c1_contains_exact_projection": marker in c1 and c1.endswith(outline.decode("utf-8")),
        "twelve_unique_slots": len(schedule) == len({row["id"] for row in schedule}) == 12,
        "six_complete_pairs": len(pairs) == 6 and all(value == {"C0", "C1"} for value in pairs.values()),
        "ordinals_fixed": [row["ordinal"] for row in schedule] == list(range(1, 13)),
        "limits_exact": config["limits"]["max_generation_requests"] == 24 and config["limits"]["max_tool_calls"] == 80 and config["limits"]["total_token_budget"] == 240000 and config["limits"]["max_output_tokens"] == 8192 and config["limits"]["max_request_bytes"] == 131072 and config["limits"]["wall_seconds"] == 1800,
        "tool_surface_exact": config["tool_surface"] == ["revision", "read", "search", "edit", "check", "test", "finish"],
    }
    result = {"schema": "alva.cl-rep-01.zero-model-validation.v1", "status": "PASS" if all(checks.values()) else "FAIL",
              "checks": checks, "model_generation_calls": 0, "input_token_counter_calls": 0}
    (HERE / "ZERO-MODEL-VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS": raise SystemExit(1)


if __name__ == "__main__": main()
