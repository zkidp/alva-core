#!/usr/bin/env python3
"""Dump compact per-workload resolver inputs (manifest + both records +
comparison dimensions) into resolver/_inputs/ for batch resolution.
"""

from __future__ import annotations

import json
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]


def compact_obligations(record: dict) -> list[dict]:
    out = []
    for o in record.get("candidate_obligations", []):
        out.append(
            {
                "id": o.get("obligation_id") or o.get("id"),
                "span": (o.get("evidence_spans") or [{}])[0].get("exact_text", ""),
                "prop": o.get("proposition", ""),
                "modality": o.get("modality", ""),
                "validity": o.get("validity", ""),
                "rules": o.get("validity_rule_trace", []),
            }
        )
    return out


def compact_gates(record: dict) -> dict:
    gates = {}
    for g in record.get("gate_traces", []):
        oid = g.get("obligation_id") or g.get("id")
        gates[oid] = {
            lbl: (
                g[lbl] if isinstance(g.get(lbl), str) else g.get(lbl, {}).get("state")
            )
            for lbl in (
                "MISSING_TRIGGER",
                "MISSING_DOMAIN_BOUNDARY",
                "MISSING_STATE_SPACE",
                "MISSING_API_CONTRACT",
            )
        }
    return gates


def main() -> None:
    manifest = json.loads(
        (GOLD / "B-ORIGINAL-INPUT-MANIFEST.json").read_text(encoding="utf-8")
    )
    adj1 = json.loads(
        (GOLD / "adjudicator-1" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8")
    )
    adj2 = json.loads(
        (GOLD / "adjudicator-2-blind" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8")
    )
    comp = json.loads(
        (GOLD / "PRE-RESOLUTION-COMPARISON-BLIND.json").read_text(encoding="utf-8")
    )
    m_by = {r["workload_id"]: r for r in manifest["records"]}
    a1_by = {r["workload_id"]: r for r in adj1["records"]}
    a2_by = {r["workload_id"]: r for r in adj2["records"]}
    d_by = {d["workload_id"]: d for d in comp["disagreements"]}

    out_dir = GOLD / "resolver" / "_inputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    batch = []
    for idx, wid in enumerate(sorted(m_by.keys()), start=1):
        m = m_by[wid]
        a1 = a1_by[wid]
        a2 = a2_by[wid]
        d = d_by.get(wid, {})
        block = "\n".join(
            [
                f"== {wid} | {m['repository']}#{m['issue_number']} | dims={d.get('disagreement_dimensions', [])}",
                f"TITLE: {m['authoritative_evidence']['title']}",
                f"BODY: {m['authoritative_evidence']['body']}",
                f"ADJ1 class={a1['class']} count={a1.get('valid_obligation_count')}",
                f"ADJ1 obligations: {json.dumps(compact_obligations(a1), ensure_ascii=False)}",
                f"ADJ1 gates: {json.dumps(compact_gates(a1), ensure_ascii=False)}",
                f"ADJ2BLIND class={a2['class']} count={a2.get('valid_obligation_count')}",
                f"ADJ2BLIND obligations: {json.dumps(compact_obligations(a2), ensure_ascii=False)}",
                f"ADJ2BLIND gates: {json.dumps(compact_gates(a2), ensure_ascii=False)}",
                "",
            ]
        )
        batch.append(block)
        if idx % 31 == 0 or idx == 186:
            part = (idx - 1) // 31 + 1
            (out_dir / f"INPUT-PART{part}.txt").write_text(
                "\n".join(batch), encoding="utf-8", newline="\n"
            )
            batch = []
    print("prepared 6 input parts")


if __name__ == "__main__":
    main()
