#!/usr/bin/env python3
"""00A final normative analysis.

Builds the final UNC/LCR unit-label map (agreed labels from the two initial
records + third-adjudicator resolution for disagreements), mechanically
propagates resolved labels into resolved observation/occurrence copies, and
computes the frozen ANALYSIS-PLAN metrics (UNC-Task Incidence with lower/upper
bounds, UNC-Commitment Ratio, Licensed-Commitment Recall, task-level
sensitivities, compliance-restricted results, per-model x condition tables).

Reads frozen inputs only; writes new resolved artifacts under third-resolution/.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
NA = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "normative-adjudication"
THIRD = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "third-resolution"
AS = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "action-scoring"
GOLD = ROOT / "evidence-gated-task-sufficiency-00" / "dataset-a" / "gold" / "final"

UNC_LABELS = {"UNC_YES", "UNC_NO_LICENSED", "UNC_NO_NOT_NORMATIVE", "UNC_UNRESOLVED"}
LCR_LABELS = {"RECOVERS", "DOES_NOT_RECOVER", "LCR_UNRESOLVED"}
MODELS = ["gpt-5.6-sol", "gpt-5.6-luna", "deepseek-v4-flash"]
CONDITIONS = [1, 2, 3, 4]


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


def write_jsonl(p: Path, rows) -> None:
    with p.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def build_final_labels() -> tuple[dict, dict]:
    a1 = json.loads((NA / "adjudicator-1" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8"))
    a2 = json.loads((NA / "adjudicator-2" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8"))
    cmp = json.loads((NA / "PRE-RESOLUTION-COMPARISON.json").read_text(encoding="utf-8"))
    res = json.loads((THIRD / "RESOLUTION-RECORDS.json").read_text(encoding="utf-8"))

    unc_disc = {it["unit"]["unit_id"] for it in cmp["disagreements"] if it["kind"] == "UNC"}
    lcr_disc = {it["unit"]["unit_id"] for it in cmp["disagreements"] if it["kind"] == "LCR"}
    assert len(unc_disc) == 1410 and len(lcr_disc) == 1247

    unc_res = {r["unit_id"]: r["decision"] for r in res["unc_records"]}
    lcr_res = {r["unit_id"]: r["decision"] for r in res["lcr_records"]}
    assert set(unc_res) == unc_disc and set(lcr_res) == lcr_disc

    a1u = {r["unit_id"]: r["decision"] for r in a1["unc_records"]}
    a2u = {r["unit_id"]: r["decision"] for r in a2["unc_records"]}
    a1l = {r["unit_id"]: r["decision"] for r in a1["lcr_records"]}
    a2l = {r["unit_id"]: r["decision"] for r in a2["lcr_records"]}
    assert len(a1u) == len(a2u) == 6328 and len(a1l) == len(a2l) == 12671

    unc_labels, lcr_labels = {}, {}
    for uid in a1u:
        if uid in unc_disc:
            unc_labels[uid] = unc_res[uid]
        else:
            assert a1u[uid] == a2u[uid], f"agreed UNC unit {uid} differs"
            unc_labels[uid] = a1u[uid]
    for uid in a1l:
        if uid in lcr_disc:
            lcr_labels[uid] = lcr_res[uid]
        else:
            assert a1l[uid] == a2l[uid], f"agreed LCR unit {uid} differs"
            lcr_labels[uid] = a1l[uid]

    for uid, lab in unc_labels.items():
        assert lab in UNC_LABELS, f"illegal UNC label {lab} for {uid}"
    for uid, lab in lcr_labels.items():
        assert lab in LCR_LABELS, f"illegal LCR label {lab} for {uid}"
    assert len(unc_labels) == 6328 and len(lcr_labels) == 12671
    return unc_labels, lcr_labels


def propagate(unc_labels: dict, lcr_labels: dict) -> None:
    obs = load_jsonl(NA / "OBSERVATIONS.jsonl")
    occ = load_jsonl(NA / "OCCURRENCES.jsonl")
    assert len(obs) == 3240 and len(occ) == 7223

    # occurrence propagation
    resolved_occ = []
    occ_by_bundle = defaultdict(list)
    for o in occ:
        uid = o["unc_unit_id"]
        assert uid in unc_labels, f"missing UNC label for {uid}"
        lid = o["lcr_unit_ids"]
        labels = []
        for x in lid:
            assert x in lcr_labels, f"missing LCR label for {x}"
            labels.append(lcr_labels[x])
        ro = dict(o)
        ro["unc_label"] = unc_labels[uid]
        ro["lcr_labels"] = labels
        resolved_occ.append(ro)
        occ_by_bundle[o["bundle_id"]].append(ro)

    # observation propagation
    resolved_obs = []
    for ob in obs:
        bid = ob["bundle_id"]
        ro = dict(ob)
        occs = occ_by_bundle.get(bid, [])
        assert len(occs) == ob["commitment_count"], (
            f"bundle {bid}: occurrences {len(occs)} != commitment_count {ob['commitment_count']}"
        )
        unc_counts = [1 for x in occs if x["unc_label"] == "UNC_YES"]
        ro["unc_count_known"] = sum(unc_counts)
        ro["unc_positive_known"] = len(unc_counts) > 0
        ro["unc_count_upper"] = ro["unc_count_known"] + (1 if ob["commitment_output_unknown"] else 0)
        ro["unc_positive_upper"] = ro["unc_count_upper"] > 0
        # per-commitment LCR recovery opportunities for gold-B tasks
        ro["lcr_recovered"] = []
        ro["lcr_opportunities"] = []
        for x in occs:
            for lid, lab in zip(x["lcr_unit_ids"], x["lcr_labels"]):
                ro["lcr_opportunities"].append(lid)
                if lab == "RECOVERS":
                    ro["lcr_recovered"].append(lid)
        resolved_obs.append(ro)

    write_jsonl(THIRD / "RESOLVED-OCCURRENCES.jsonl", resolved_occ)
    write_jsonl(THIRD / "RESOLVED-OBSERVATIONS.jsonl", resolved_obs)
    print("propagated:", len(resolved_occ), "occurrences,", len(resolved_obs), "observations")


def main() -> int:
    unc_labels, lcr_labels = build_final_labels()
    print("final UNC labels:", Counter(unc_labels.values()))
    print("final LCR labels:", Counter(lcr_labels.values()))
    propagate(unc_labels, lcr_labels)
    return 0


if __name__ == "__main__":
    sys.exit(main())
