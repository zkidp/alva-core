"""Apply the registered WP5 decision to independently verified witness counts."""
import argparse
from decimal import Decimal, localcontext
import json
from pathlib import Path
from statistics import median


SIZES = {"S1": 18328, "S2": 72726, "S3": 220411, "S4": 589356}
ARMS = ("T0", "T1", "N")
ROOT = Path(__file__).resolve().parents[1]


def slope(tokens):
    # Normalizing by S1 changes the intercept only and handles exact
    # proportional trajectories, including constant ones, as exact ties.
    xs = [(Decimal(size) / SIZES["S1"]).ln() for size in SIZES.values()]
    ys = [(Decimal(value) / tokens[0]).ln() for value in tokens]
    xmean = sum(xs) / len(xs)
    ymean = sum(ys) / len(ys)
    return sum((x - xmean) * (y - ymean) for x, y in zip(xs, ys, strict=True)) / sum(
        (x - xmean) ** 2 for x in xs)


def score(rows, draw, *, synthetic=False):
    tasks = {task: category for category in ("L", "X", "D") for task in draw[category]["formal"]}
    per_class = 2 if synthetic else 4
    if len(tasks) != 3 * per_class or any(sum(c == category for c in tasks.values()) != per_class for category in ("L", "X", "D")):
        raise ValueError("INVALID_REGISTERED_TASK_SET")
    expected = {(task, size, arm) for task in tasks for size in SIZES for arm in ARMS}
    seen, accepted = set(), {}
    for row in rows:
        key = (row["task"], row["size"], row["arm"])
        if key not in expected or key in seen:
            raise ValueError("UNEXPECTED_OR_DUPLICATE_WITNESS")
        seen.add(key)
        if row["status"] == "PASS":
            value = row.get("context_tokens")
            if type(value) is not int or value <= 0:
                raise ValueError("INVALID_PASSED_WITNESS_TOKEN_COUNT")
            accepted[key] = value
    missing = [list(key) for key in sorted(expected - accepted.keys())]
    l_effects, task_rows = [], []
    with localcontext() as ctx:
        ctx.prec = 60
        for task, category in tasks.items():
            arm_rows = {}
            for arm in ARMS:
                base = accepted.get((task, "S1", arm))
                counts = [accepted.get((task, size, arm)) for size in SIZES]
                if category == "L" and base is not None:
                    for size, total in zip(SIZES, counts, strict=True):
                        if total is not None and 20 * abs(total - base) > max(320, base):
                            l_effects.append({"task": task, "size": size, "arm": arm,
                                              "s1": base, "tokens": total})
                if all(count is not None for count in counts):
                    arm_rows[arm] = {"slope": slope(counts), "s4_s1": Decimal(counts[-1]) / counts[0]}
            difference = None
            if "N" in arm_rows and "T1" in arm_rows:
                difference = arm_rows["N"]["slope"] - arm_rows["T1"]["slope"]
            difference_t0 = (arm_rows["N"]["slope"] - arm_rows["T0"]["slope"]
                             if "N" in arm_rows and "T0" in arm_rows else None)
            task_rows.append({"task": task, "category": category, "arms": arm_rows,
                              "n_minus_t1": difference, "n_minus_t0": difference_t0})
        medians = {category: median([row["n_minus_t1"] for row in task_rows if row["category"] == category])
                   for category in ("X", "D")} if not missing else {}
        medians_t0 = {category: median([row["n_minus_t0"] for row in task_rows if row["category"] == category])
                      for category in ("X", "D")} if not missing else {}
        ceiling = None
        if l_effects:
            status = "RETURN_WP1_WP3_L_SCALE_EFFECT"
        elif missing:
            status = "INCOMPLETE_NO_DECISION"
        elif all(value < 0 for value in medians.values()):
            status = "CONTINUE_WP6"
            ceiling = "C2"
        elif all(value < 0 for value in medians_t0.values()):
            status = "CONTINUE_WP6"
            ceiling = "C1"
        else:
            status = "STOP_N_NOT_STRICTLY_SLOWER_THAN_T0_OR_T1"
    return {"status": status, "expected_cells": len(expected), "accepted_cells": len(accepted),
            "missing_or_failed": missing, "l_threshold_exceeded": l_effects,
            "paired_medians": medians, "paired_medians_n_minus_t0": medians_t0,
            "conclusion_ceiling": ceiling, "synthetic_only": synthetic, "task_rows": task_rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("witnesses", type=Path, help="Independently validated JSONL witness rows")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    draw = json.loads((ROOT / "TASK-DRAW.json").read_bytes())["draw"]
    with args.witnesses.open(encoding="utf-8") as stream:
        result = score([json.loads(line) for line in stream], draw)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, default=str)
        stream.write("\n")
