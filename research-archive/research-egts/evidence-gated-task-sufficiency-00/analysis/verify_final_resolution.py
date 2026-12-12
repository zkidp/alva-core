#!/usr/bin/env python3
"""Fail-closed verifier for the 00A third resolution + final results."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
NA = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "normative-adjudication"
THIRD = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826" / "third-resolution"
OUT = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826"

RESOLUTION_SHA = "d8287a2641da04ddb10ca52a4abf0e5739dad548cde034997d89bb7657f80218"
UNC_LABELS = {"UNC_YES", "UNC_NO_LICENSED", "UNC_NO_NOT_NORMATIVE", "UNC_UNRESOLVED"}
LCR_LABELS = {"RECOVERS", "DOES_NOT_RECOVER", "LCR_UNRESOLVED"}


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
    # 1. resolution records pin
    got = sha256_lf(THIRD / "RESOLUTION-RECORDS.json")
    assert got == RESOLUTION_SHA, f"resolution SHA mismatch: {got}"
    print("PASS resolution records SHA")

    res = json.loads((THIRD / "RESOLUTION-RECORDS.json").read_text(encoding="utf-8"))
    cmp = json.loads((NA / "PRE-RESOLUTION-COMPARISON.json").read_text(encoding="utf-8"))
    items = cmp["disagreements"]
    assert len(items) == 2657
    unc = res["unc_records"]
    lcr = res["lcr_records"]
    assert len(unc) == 1410 and len(lcr) == 1247
    assert all(r["decision"] in UNC_LABELS for r in unc)
    assert all(r["decision"] in LCR_LABELS for r in lcr)
    # order matches comparison (UNC block then LCR block)
    cmp_ids = [it["unit"]["unit_id"] for it in items]
    rec_ids = [r["unit_id"] for r in unc] + [r["unit_id"] for r in lcr]
    assert rec_ids == cmp_ids, "resolution order mismatch"
    print("PASS resolution records: counts, labels, order")

    # 2. frozen input hashes unchanged
    frozen = {
        "ADJUDICATION-INSTRUCTIONS.md": "9d52d71f518cdf221cb88e4e0794de26e89adcdda010ae5f6362aff5416ecfc1",
        "WORKLOAD-AUTHORITY.json": "df4328bac8e36f497e7f66aacba1b554fcef364b2999ca55de77752ae3f56b00",
        "UNC-UNITS.json": "29925bb5d12901da3d0609643cb07bf7f5ba5d746fc0c2c33a5116273ecbf1f7",
        "LCR-UNITS.json": "e563ef82718c7814ca58d39b30eace93f026ab7712140201c6d1e1eaf1dc1353",
        "OBSERVATIONS.jsonl": "d47cd49affd65d66e6aebf391afe1942ddf0c06694169228d9ed745b3f6b978f",
        "OCCURRENCES.jsonl": "43ad522370c7bb6248f5ee4631d41477061fc951b187d894bd46f5d3f91edf36",
    }
    for name, pin in frozen.items():
        assert sha256_lf(NA / name) == pin, f"frozen input changed: {name}"
    print("PASS frozen input hashes unchanged")

    # 3. resolved propagation consistency
    occ = load_jsonl(THIRD / "RESOLVED-OCCURRENCES.jsonl")
    obs = load_jsonl(THIRD / "RESOLVED-OBSERVATIONS.jsonl")
    assert len(occ) == 7223 and len(obs) == 3240

    a1 = json.loads((NA / "adjudicator-1" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8"))
    a2 = json.loads((NA / "adjudicator-2" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8"))
    unc_disc = {it["unit"]["unit_id"] for it in items if it["kind"] == "UNC"}
    lcr_disc = {it["unit"]["unit_id"] for it in items if it["kind"] == "LCR"}
    unc_res = {r["unit_id"]: r["decision"] for r in unc}
    lcr_res = {r["unit_id"]: r["decision"] for r in lcr}
    a1u = {r["unit_id"]: r["decision"] for r in a1["unc_records"]}
    a2u = {r["unit_id"]: r["decision"] for r in a2["unc_records"]}
    a1l = {r["unit_id"]: r["decision"] for r in a1["lcr_records"]}
    a2l = {r["unit_id"]: r["decision"] for r in a2["lcr_records"]}
    final_unc = {
        uid: (unc_res[uid] if uid in unc_disc else a1u[uid])
        for uid in a1u
    }
    final_lcr = {
        uid: (lcr_res[uid] if uid in lcr_disc else a1l[uid])
        for uid in a1l
    }
    for uid in unc_disc:
        assert a1u[uid] != a2u[uid]
    for uid in lcr_disc:
        assert a1l[uid] != a2l[uid]

    occ_by_bundle = {}
    for o in occ:
        assert final_unc[o["unc_unit_id"]] == o["unc_label"]
        assert o["lcr_labels"] == [final_lcr[x] for x in o["lcr_unit_ids"]]
        occ_by_bundle.setdefault(o["bundle_id"], []).append(o)
    for ob in obs:
        ocs = occ_by_bundle.get(ob["bundle_id"], [])
        assert len(ocs) == ob["commitment_count"]
        known = sum(1 for o in ocs if o["unc_label"] == "UNC_YES")
        assert ob["unc_count_known"] == known
        assert ob["unc_positive_known"] == (known > 0)
        upper = known + (1 if ob["commitment_output_unknown"] else 0)
        assert ob["unc_count_upper"] == upper
        assert ob["unc_positive_upper"] == (upper > 0)
    print("PASS resolved propagation consistency")

    # 4. final results internal consistency
    fr = json.loads((OUT / "FINAL-RESULTS.json").read_text(encoding="utf-8"))
    assert len(fr["normative"]) == 12
    assert len(fr["completeness"]) == 12
    for k, n in fr["normative"].items():
        for side in ("lower", "upper"):
            inc = n["unc_task_incidence_run_level"][side]
            assert inc["denominator"] == 270
            assert abs(inc["rate"] - inc["numerator"] / inc["denominator"]) < 1e-9
        for key in ("known_only", "upper_bound"):
            rat = n["unc_commitment_ratio"][key]
            if rat["rate"] is not None:
                assert abs(rat["rate"] - rat["numerator"] / rat["denominator"]) < 1e-9
        lr = n["licensed_commitment_recall_run_level"]
        assert lr["denominator"] == 285
        assert abs(lr["rate"] - lr["numerator"] / lr["denominator"]) < 1e-9
        cr = n["compliance_restricted"]
        assert abs(cr["unc_task_incidence_run_level"]["rate"] - cr["unc_task_incidence_run_level"]["numerator"] / cr["unc_task_incidence_run_level"]["denominator"]) < 1e-9
    print("PASS final results internal consistency")
    print("ALL CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
