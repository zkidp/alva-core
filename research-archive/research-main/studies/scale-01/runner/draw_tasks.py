"""Apply revision 5's draw to completed qualification records."""
import argparse
import json
from pathlib import Path
import random


def draw(records, seal):
    expected = {f"{category}{index:02}" for category in "LXD" for index in range(1, 7)}
    if set(records) != expected:
        raise ValueError("Expected one qualification record for each of the 18 sealed tasks")
    for task, checks in records.items():
        if set(checks) != set("abcd") or any(type(result) is not bool for result in checks.values()):
            raise ValueError(f"Incomplete qualification for {task}")
    eligible = {category: sorted(task for task in expected if task.startswith(category)
                                 and all(records[task].values())) for category in "LXD"}
    shortages = {category: len(tasks) for category, tasks in eligible.items() if len(tasks) < 5}
    if shortages:
        raise ValueError(f"Fewer than five eligible tasks in a category: {shortages}")
    seed = "SCALE-01-DRAW|" + seal["sha256"]
    rng = random.Random(seed)
    result = {}
    for category, tasks in eligible.items():
        rng.shuffle(tasks)
        result[category] = {"pilot": tasks[0], "formal": tasks[1:5], "reserve": tasks[5:]}
    return {"seed": seed, "category_order": list(eligible), "draw": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("qualifications", type=Path)
    args = parser.parse_args()
    seal_path = Path(__file__).resolve().parents[1] / "WP2-DELIVERY-SEAL.json"
    print(json.dumps(draw(json.loads(args.qualifications.read_text(encoding="utf-8")),
                          json.loads(seal_path.read_text(encoding="utf-8"))), indent=2))
