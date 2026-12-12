from __future__ import annotations

import json
import math
from pathlib import Path

from scipy.stats import nct, norm


HERE = Path(__file__).resolve().parent
ALPHA = 0.05
TARGET_POWER = 0.90
NULL_BOUNDARY = 1.0
PLANNING_ALTERNATIVE = 2.0
EFF01_PAIRED_SD = 2.24576896872086
SD_GRID = [EFF01_PAIRED_SD, EFF01_PAIRED_SD * 1.25, EFF01_PAIRED_SD * 1.50]
ALTERNATIVES = [1.0, 1.5, 2.0, 2.5]
CALIBRATED_CRITICAL = float(norm.ppf(0.99))


def power(n: int, mean: float, sd: float) -> float:
    noncentrality = (mean - NULL_BOUNDARY) * math.sqrt(n) / sd
    return float(nct.sf(CALIBRATED_CRITICAL, n - 1, noncentrality))


def main() -> None:
    search = []
    selected = None
    for n in range(2, 2001):
        powers = [power(n, PLANNING_ALTERNATIVE, sd) for sd in SD_GRID]
        search.append({"n": n, "minimum_power_at_planning_alternative": min(powers)})
        if min(powers) >= TARGET_POWER:
            selected = n
            break
    if selected is None:
        raise RuntimeError("EFFICIENCY_N_NOT_FOUND")
    grid = [
        {"true_delta_M": alternative, "paired_sd": sd, "n": selected, "power": power(selected, alternative, sd)}
        for alternative in ALTERNATIVES for sd in SD_GRID
    ]
    output = {
        "schema": "alva.eco-00.power-efficiency.v1",
        "status": "PASS",
        "method": "noncentral Student-t power for the frozen simulation-calibrated studentized paired-mean procedure",
        "calibrated_critical_value": CALIBRATED_CRITICAL,
        "alpha_one_sided": ALPHA,
        "target_power": TARGET_POWER,
        "null_boundary_delta_M": NULL_BOUNDARY,
        "planning_alternative_delta_M": PLANNING_ALTERNATIVE,
        "planning_rationale": "Two requests per task is prospectively useful and clearly exceeds the one-request minimum; it is not the EFF-01 observed mean.",
        "eff01_used_only_for_paired_sd": EFF01_PAIRED_SD,
        "nuisance_sd_grid": SD_GRID,
        "N_efficiency": selected,
        "search": search,
        "power_grid_at_selected_n": grid,
        "provider_generation_calls": 0,
        "input_token_calls": 0,
    }
    (HERE / "POWER-EFFICIENCY.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
