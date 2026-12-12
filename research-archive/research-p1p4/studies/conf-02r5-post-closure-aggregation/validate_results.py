"""Read-only validation of the public CONF-02R5 479+1 result freeze."""
import argparse
import hashlib
import json
from pathlib import Path


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(root):
    checks = {}
    output_freeze = load(root / "OUTPUT-FREEZE.json")
    checks["output_hashes"] = all(sha(root / name) == expected for name, expected in output_freeze["artifacts"].items())
    validation = load(root / "VALIDATION.json")
    checks["validation"] = validation["status"] == "CONF_02R5_CALIBRATION_COMPLETE_FROZEN" and validation["failure_count"] == 0 and all(validation["checks"].values())
    slots = load(root / "CALIBRATION-SLOT-RESULTS.json")
    checks["slot_rows"] = len(slots["slots"]) == slots["counts"]["scheduled"] == slots["counts"]["positions_disposed"] == 480
    checks["slot_order"] = [row["slot"] for row in slots["slots"]] == list(range(1, 481))
    checks["479_plus_1"] = slots["counts"]["scientifically_evaluable"] == 479 and slots["counts"]["infrastructure_invalid"] == 1
    invalid = [row for row in slots["slots"] if not row["scientifically_evaluable"]]
    checks["slot_062_null"] = len(invalid) == 1 and invalid[0]["slot"] == 62 and all(invalid[0][key] is None for key in ("scientific_outcome", "terminal", "classification", "correctness"))
    ctrl = load(root / "CTRL-TEMPLATE-METRICS.json")
    checks["ctrl_8x20"] = ctrl["ctrl_evaluable_total"] == 160 and len(ctrl["templates"]) == 8 and all(row["ctrl_runs"] == 20 for row in ctrl["templates"])
    cells = load(root / "THREE-ARM-CALIBRATION-CELLS.json")
    checks["cell_denominators"] = all(
        row["arm_cells"][arm]["n"] == (19 if row["template_id"] == "CONF-CAL5-C-EXPORT-01" and arm == "BEHAV_SUPPORT" else 20)
        for row in cells["templates"] for arm in ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT")
    )
    grid = load(root / "THRESHOLD-GRID-EVALUATION.json")
    checks["grid"] = grid["grid_count"] == len(grid["rows"]) == 243 and not grid["selection_performed"] and not grid["power_consulted_for_selection"]
    freeze = load(root / "CONF-03-INPUT-FREEZE.json")
    decision_keys = (
        "threshold_selected", "delta_i_selected", "final_power_decision_run", "formal_n_c_selected",
        "formal_n_b_selected", "formal_replicate_count_selected", "formal_tasks_generated", "formal_execution",
    )
    checks["no_conf03_decision"] = freeze["status"] == "READY_FOR_CONF_03_DECISION_ONLY" and not any(freeze[key] for key in decision_keys)
    checks["no_secret_pattern"] = not any(b"sk-" in path.read_bytes() for path in root.iterdir() if path.is_file())
    result = {
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "check_count": len(checks),
        "failure_count": sum(not value for value in checks.values()),
        "provider_calls": 0,
    }
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(0 if result["status"] == "PASS" else 2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    main(args.root)
