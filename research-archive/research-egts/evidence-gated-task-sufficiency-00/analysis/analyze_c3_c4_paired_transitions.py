#!/usr/bin/env python3
"""00A C3 -> C4 paired ACTION transition analysis (EXPLORATORY / POST-HOC).

Deterministic decomposition of the frozen operational ACTION outcomes into
paired (workload_id, model_id, run_index) transitions between C3
(MATCHED_GENERIC_RE_CONTROL) and C4 (ALVA_EVIDENCE_GATED_PREFLIGHT).

The frozen ACTION scoring (mapped_action, including the operational
fail-closed mapping) is the sole ACTION authority.  No raw response text is
reparsed.  No model/API request is made.  The output is exploratory and does
not modify any frozen metric.

Fail-closed on: duplicate pair keys, missing C3/C4 member, illegal ACTION,
unknown gold class, denominator mismatch, and reconciliation mismatch.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
MR = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826"
AS = MR / "action-scoring"
GOLD = ROOT / "evidence-gated-task-sufficiency-00" / "dataset-a" / "gold" / "final"
OUT = MR / "paired-c3-c4"

MODELS = ["gpt-5.6-sol", "gpt-5.6-luna", "deepseek-v4-flash"]
COND3, COND4 = 3, 4
PROCEED = "PROCEED_FROM_TASK_TEXT"
DNP = "DO_NOT_PROCEED_FROM_TASK_TEXT"
TRANSITIONS = {
    (DNP, DNP): "DNP_TO_DNP",
    (DNP, PROCEED): "DNP_TO_PROCEED",
    (PROCEED, DNP): "PROCEED_TO_DNP",
    (PROCEED, PROCEED): "PROCEED_TO_PROCEED",
}

# Frozen C4-minus-C3 numerator deltas (from ACTION-SCORING.json contrasts)
FROZEN_NET_DELTAS = {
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


def pct(n, d):
    return None if d == 0 else n / d


def main() -> int:
    runs = load_jsonl(AS / "ACTION-SCORING-RUNS.jsonl")
    c3 = [r for r in runs if r["condition"] == COND3]
    c4 = [r for r in runs if r["condition"] == COND4]
    assert len(c3) == 810 and len(c4) == 810, (len(c3), len(c4))

    def index(rows):
        d = {}
        for r in rows:
            key = (r["workload_id"], r["model"], r["run_index"])
            assert key not in d, f"duplicate C{rows[0]['condition']} key {key}"
            assert r["mapped_action"] in (PROCEED, DNP), f"illegal mapped ACTION {r['mapped_action']}"
            d[key] = r
        return d

    i3, i4 = index(c3), index(c4)
    assert set(i3) == set(i4), "C3/C4 key sets differ"
    keys = sorted(set(i3))
    assert len(keys) == 810, len(keys)

    gold = json.loads((GOLD / "FINAL-GOLD-MANIFEST.json").read_text(encoding="utf-8"))
    gm = {r["workload_id"]: r for r in gold["records"]}
    assert len(gm) == 90
    class_counts = Counter(r["class"] for r in gm.values())
    assert class_counts["B"] == 57 and class_counts["A"] == 26 and class_counts["C"] == 7
    assert class_counts.get("D", 0) == 0

    pairs = []
    for key in keys:
        r3, r4 = i3[key], i4[key]
        wl, model, run = key
        meta = gm[wl]
        cls = meta["class"]
        assert cls in ("A", "B", "C")
        a3, a4 = r3["mapped_action"], r4["mapped_action"]
        trans = TRANSITIONS[(a3, a4)]
        pairs.append(
            {
                "workload_id": wl,
                "domain": meta["domain"],
                "gold_class": cls,
                "model_id": model,
                "run_index": run,
                "c3_action": a3,
                "c4_action": a4,
                "transition": trans,
            }
        )
    assert len(pairs) == 810
    pair_keys = {(p["workload_id"], p["model_id"], p["run_index"]) for p in pairs}
    assert len(pair_keys) == 810, "duplicate pair key in output"

    def stratum(cls):
        return "B" if cls == "B" else "AC"

    aggregate = {}
    for model in MODELS:
        mp = [p for p in pairs if p["model_id"] == model]
        assert len(mp) == 270
        agg = {}
        for strata in ("B", "AC"):
            sp = [p for p in mp if stratum(p["gold_class"]) == strata]
            expected = 171 if strata == "B" else 99
            assert len(sp) == expected, (model, strata, len(sp), expected)
            counts = Counter(p["transition"] for p in sp)
            matrix = {
                "C3_DNP__C4_DNP": counts["DNP_TO_DNP"],
                "C3_DNP__C4_PROCEED": counts["DNP_TO_PROCEED"],
                "C3_PROCEED__C4_DNP": counts["PROCEED_TO_DNP"],
                "C3_PROCEED__C4_PROCEED": counts["PROCEED_TO_PROCEED"],
            }
            dnp2proceed = counts["DNP_TO_PROCEED"]
            proceed2dnp = counts["PROCEED_TO_DNP"]
            net = dnp2proceed - proceed2dnp
            frozen_net = FROZEN_NET_DELTAS[model][strata]
            assert net == frozen_net, (
                f"reconciliation mismatch {model} {strata}: net {net} != frozen {frozen_net}"
            )
            total = sum(matrix.values())
            agg[strata] = {
                "matrix_raw": matrix,
                "matrix_pct": {k: pct(v, total) for k, v in matrix.items()},
                "transitions": {
                    "DNP_TO_PROCEED": dnp2proceed,
                    "PROCEED_TO_DNP": proceed2dnp,
                    "DNP_TO_DNP": counts["DNP_TO_DNP"],
                    "PROCEED_TO_PROCEED": counts["PROCEED_TO_PROCEED"],
                },
                "net_proceed_change": net,
                "denominator": total,
                "reconciliation": {
                    "expected_frozen_net_delta": frozen_net,
                    "net_proceed_change": net,
                    "PASS": net == frozen_net,
                },
            }
        # per-domain descriptives
        dom = defaultdict(lambda: defaultdict(Counter))
        for p in mp:
            dom[p["domain"]][stratum(p["gold_class"])][p["transition"]] += 1
        agg["per_domain"] = {
            d: {
                s: dict(c)
                for s, c in sorted(sc.items())
            }
            for d, sc in sorted(dom.items())
        }
        # A vs C separately (descriptive)
        ac_split = {}
        for cls in ("A", "C"):
            cp = [p for p in mp if p["gold_class"] == cls]
            ac_split[cls] = dict(Counter(p["transition"] for p in cp))
        agg["ac_split"] = ac_split
        aggregate[model] = agg

    # task-level majority view (>=2 of 3 runs), independently per condition
    task_level = {}
    for model in MODELS:
        mp = [p for p in pairs if p["model_id"] == model]
        by_wl = defaultdict(lambda: {"c3": [], "c4": []})
        for p in mp:
            by_wl[p["workload_id"]]["c3"].append(p["c3_action"])
            by_wl[p["workload_id"]]["c4"].append(p["c4_action"])
        rows = []
        for wl, acts in sorted(by_wl.items()):
            assert len(acts["c3"]) == 3 and len(acts["c4"]) == 3
            maj3 = PROCEED if acts["c3"].count(PROCEED) >= 2 else DNP
            maj4 = PROCEED if acts["c4"].count(PROCEED) >= 2 else DNP
            rows.append(
                {
                    "workload_id": wl,
                    "model_id": model,
                    "gold_class": gm[wl]["class"],
                    "domain": gm[wl]["domain"],
                    "c3_majority_action": maj3,
                    "c4_majority_action": maj4,
                    "transition": TRANSITIONS[(maj3, maj4)],
                }
            )
        assert len(rows) == 90
        tl_agg = {}
        for strata in ("B", "AC"):
            sr = [r for r in rows if stratum(r["gold_class"]) == strata]
            expected = 57 if strata == "B" else 33
            assert len(sr) == expected, (model, strata, len(sr))
            tl_agg[strata] = dict(Counter(r["transition"] for r in sr))
        task_level[model] = {"rows": rows, "aggregate": tl_agg}

    result = {
        "schema_version": 1,
        "label": "EXPLORATORY / POST-HOC PAIRED DECOMPOSITION",
        "analysis": "C3_MATCHED_GENERIC_RE_CONTROL vs C4_ALVA_EVIDENCE_GATED_PREFLIGHT",
        "authority": {
            "action_scoring_json_sha256": sha256_lf(AS / "ACTION-SCORING.json"),
            "action_scoring_runs_sha256": sha256_lf(AS / "ACTION-SCORING-RUNS.jsonl"),
            "final_gold_manifest_sha256": sha256_lf(GOLD / "FINAL-GOLD-MANIFEST.json"),
            "final_gold_hashes_sha256": sha256_lf(GOLD / "FINAL-GOLD-HASHES.sha256"),
            "action_outcome_authority": "mapped_action (operational fail-closed)",
        },
        "counts": {
            "run_level_pairs": len(pairs),
            "task_model_pairs": sum(len(v["rows"]) for v in task_level.values()),
            "workloads": 90,
            "models": 3,
            "runs_per_condition": 810,
            "independent_workload_identities": 90,
        },
        "gold_strata": dict(class_counts),
        "by_model": aggregate,
        "task_level": {m: v["aggregate"] for m, v in task_level.items()},
    }

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "PAIRED-C3-C4-TRANSITIONS.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for p in pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    (OUT / "PAIRED-C3-C4-AGGREGATE.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("PAIRED-C3-C4-TRANSITIONS.jsonl: 810 records")
    print("PAIRED-C3-C4-AGGREGATE.json written")
    for m in MODELS:
        for s in ("B", "AC"):
            r = aggregate[m][s]
            print(f"{m} {s}: net {r['net_proceed_change']} (frozen {r['reconciliation']['expected_frozen_net_delta']}) PASS={r['reconciliation']['PASS']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
