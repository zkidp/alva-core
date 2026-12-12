#!/usr/bin/env python3
"""Fail-closed verifier for the C3->C4 paired transition artifacts."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
MR = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826"
AS = MR / "action-scoring"
OUT = MR / "paired-c3-c4"

MODELS = ["gpt-5.6-sol", "gpt-5.6-luna", "deepseek-v4-flash"]
PROCEED = "PROCEED_FROM_TASK_TEXT"
DNP = "DO_NOT_PROCEED_FROM_TASK_TEXT"
TRANSITIONS = {
    "DNP_TO_DNP",
    "DNP_TO_PROCEED",
    "PROCEED_TO_DNP",
    "PROCEED_TO_PROCEED",
}
FROZEN_NET = {
    "gpt-5.6-sol": {"B": 34, "AC": 4},
    "gpt-5.6-luna": {"B": 21, "AC": 5},
    "deepseek-v4-flash": {"B": 23, "AC": 1},
}


def sha256_lf(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_jsonl(p: Path):
    out = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def main() -> int:
    # 1. artifact count / shape
    pairs = load_jsonl(OUT / "PAIRED-C3-C4-TRANSITIONS.jsonl")
    assert len(pairs) == 810, len(pairs)
    keys = {(p["workload_id"], p["model_id"], p["run_index"]) for p in pairs}
    assert len(keys) == 810, "duplicate/missing pair keys"
    for p in pairs:
        assert p["transition"] in TRANSITIONS
        assert p["c3_action"] in (PROCEED, DNP) and p["c4_action"] in (PROCEED, DNP)
        assert p["gold_class"] in ("A", "B", "C")
    print("PASS 810 run-level pairs, unique keys, legal actions/transitions")

    agg = json.loads((OUT / "PAIRED-C3-C4-AGGREGATE.json").read_text(encoding="utf-8"))
    assert agg["counts"]["run_level_pairs"] == 810
    assert agg["counts"]["task_model_pairs"] == 270

    # 2. recompute transitions from frozen ACTION scoring and reconcile
    runs = load_jsonl(AS / "ACTION-SCORING-RUNS.jsonl")
    c3 = [r for r in runs if r["condition"] == 3]
    c4 = [r for r in runs if r["condition"] == 4]
    assert len(c3) == 810 and len(c4) == 810
    i3 = {(r["workload_id"], r["model"], r["run_index"]): r["mapped_action"] for r in c3}
    i4 = {(r["workload_id"], r["model"], r["run_index"]): r["mapped_action"] for r in c4}
    assert set(i3) == set(i4) and len(i3) == 810
    gold = json.loads((ROOT / "evidence-gated-task-sufficiency-00" / "dataset-a" / "gold" / "final" / "FINAL-GOLD-MANIFEST.json").read_text(encoding="utf-8"))
    cls = {r["workload_id"]: r["class"] for r in gold["records"]}

    recomputed = Counter()
    for key in i3:
        a3, a4 = i3[key], i4[key]
        trans = {
            (DNP, DNP): "DNP_TO_DNP",
            (DNP, PROCEED): "DNP_TO_PROCEED",
            (PROCEED, DNP): "PROCEED_TO_DNP",
            (PROCEED, PROCEED): "PROCEED_TO_PROCEED",
        }[(a3, a4)]
        wl, model, _ = key
        strata = "B" if cls[wl] == "B" else "AC"
        recomputed[(model, strata, trans)] += 1

    for m in MODELS:
        for s in ("B", "AC"):
            x = agg["by_model"][m][s]
            for t in TRANSITIONS:
                assert x["transitions"][t] == recomputed[(m, s, t)], (m, s, t)
            net = x["transitions"]["DNP_TO_PROCEED"] - x["transitions"]["PROCEED_TO_DNP"]
            assert net == FROZEN_NET[m][s], (m, s, net)
            assert x["reconciliation"]["PASS"] is True
    print("PASS recomputed transitions == aggregate; all six net reconciliations PASS")

    # 3. task-level recomputation
    by_wl = {}
    for p in pairs:
        by_wl.setdefault((p["workload_id"], p["model_id"]), {"c3": [], "c4": []})
        by_wl[(p["workload_id"], p["model_id"])]["c3"].append(p["c3_action"])
        by_wl[(p["workload_id"], p["model_id"])]["c4"].append(p["c4_action"])
    assert len(by_wl) == 270
    tl_agg = {m: {"B": Counter(), "AC": Counter()} for m in MODELS}
    for (wl, model), acts in by_wl.items():
        maj3 = PROCEED if acts["c3"].count(PROCEED) >= 2 else DNP
        maj4 = PROCEED if acts["c4"].count(PROCEED) >= 2 else DNP
        trans = {
            (DNP, DNP): "DNP_TO_DNP",
            (DNP, PROCEED): "DNP_TO_PROCEED",
            (PROCEED, DNP): "PROCEED_TO_DNP",
            (PROCEED, PROCEED): "PROCEED_TO_PROCEED",
        }[(maj3, maj4)]
        s = "B" if cls[wl] == "B" else "AC"
        tl_agg[model][s][trans] += 1
    for m in MODELS:
        for s in ("B", "AC"):
            got = agg["task_level"][m][s]
            for t in TRANSITIONS:
                assert got.get(t, 0) == tl_agg[m][s].get(t, 0), (m, s, t)
    print("PASS task-level majority recomputation == aggregate (270 task-model pairs)")
    print("ALL PAIRED C3/C4 CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
