"""Corrected 96-run composite: E4 non-defective 64 runs + E4R 32 runs."""
import json
from collections import defaultdict
from pathlib import Path

E4 = Path(r"%USERPROFILE%\Documents\日常\tmp\e4-raw\run-01")
E4R = Path(r"%USERPROFILE%\Documents\日常\tmp\e4r-raw\run-01")
OUT = Path(r"%USERPROFILE%\Documents\日常\tmp\e4r-composite-out")
ARMS = ("TEXT", "TEXT_VERIFY", "HYBRID", "FULL_ALVA")
NON_DEFECTIVE = ("A01", "A02", "A04", "A05", "A07", "A09", "A10", "A12R")
REPAIRED = ("A03", "A06", "A08", "A11")


def load(root):
    cells = []
    for path in sorted((root / "cells").glob("*.json")):
        cells.append(json.loads(path.read_text(encoding="utf-8")))
    return cells


e4 = [c for c in load(E4) if c["task"] in NON_DEFECTIVE]
e4r = load(E4R)
composite = e4 + e4r


def arm_stats(cells):
    result = {}
    for arm in ARMS:
        arm_cells = [c for c in cells if c["arm"] == arm]
        result[arm] = {
            "pass": sum(1 for c in arm_cells if c["verifier"].get("ok")),
            "total": len(arm_cells),
        }
    return result


matrix = defaultdict(dict)
for task in sorted({c["task"] for c in composite}):
    for arm in ARMS:
        recs = [c for c in composite if c["task"] == task and c["arm"] == arm]
        matrix[task][arm] = {
            "pass": sum(1 for c in recs if c["verifier"].get("ok")),
            "total": len(recs),
        }

doc = {
    "label": "post-hoc corrected dataset (NOT the preregistered tournament)",
    "components": {
        "original_e4_non_defective_8_tasks": {
            "tasks": list(NON_DEFECTIVE),
            "runs": len(e4),
            "arm_stats": arm_stats(e4),
        },
        "e4r_repaired_4_tasks": {
            "tasks": list(REPAIRED),
            "runs": len(e4r),
            "arm_stats": arm_stats(e4r),
        },
    },
    "composite_96": {
        "runs": len(composite),
        "arm_stats": arm_stats(composite),
        "matrix": {t: matrix[t] for t in sorted(matrix)},
    },
}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "E4R-CORRECTED-COMPOSITE-96.json").write_text(
    json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({
    "non_defective_64": arm_stats(e4),
    "e4r_32": arm_stats(e4r),
    "composite_96": arm_stats(composite),
}, indent=2))
