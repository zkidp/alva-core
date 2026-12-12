#!/usr/bin/env python3
"""Assemble the B-original third-adjudication RESOLUTION-RECORDS.json from
the resolver's per-part decision JSONL + frozen inputs, then validate.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]
REPO = GOLD.parents[2]
BRANCH = "codex/evidence-gated-task-sufficiency-00"


def committed_bytes(rel: str) -> bytes:
    out = subprocess.run(
        ["git", "-C", str(REPO), "show", f"{BRANCH}:{rel}"],
        capture_output=True,
        check=True,
    ).stdout
    return out


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().upper()


def rel(p: Path) -> str:
    return str(p.relative_to(REPO)).replace("\\", "/")


CLASS_NAMES = {
    "A": "NO_VALID_SEMANTIC_OBLIGATION",
    "B": "VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED",
    "C": "BOUNDARY_BLOCKED_QUALIFYING",
    "D": "UNRESOLVED",
}

BRANCHES = {
    "A": "branch A: zero valid obligations and no unresolved candidate",
    "B": "branch B: at least one valid obligation and all outcome-changing gate judgments determinate negative/non-applicable",
    "C": "branch C: at least one valid obligation with a DETERMINATE_YES missing-info label (C precedence)",
    "D": "branch D: valid-obligation existence or outcome-changing judgment cannot be adjudicated without guessing",
}


def load_decisions() -> dict:
    out = {}
    work = GOLD / "resolver" / "_work"
    for part in range(1, 7):
        p = work / f"DECISIONS-PART{part}.jsonl"
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            out[d["wid"]] = d
    return out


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
    instr = (GOLD / "B-ORIGINAL-THIRD-ADJUDICATION-INSTRUCTIONS.md").read_bytes()

    m_by = {r["workload_id"]: r for r in manifest["records"]}
    a1_by = {r["workload_id"]: r for r in adj1["records"]}
    a2_by = {r["workload_id"]: r for r in adj2["records"]}
    d_by = {d["workload_id"]: d for d in comp["disagreements"]}
    dec = load_decisions()

    order = sorted(m_by.keys())
    assert order == [f"B{i:03d}" for i in range(1, 187)], "input order must be B001..B186"
    assert set(dec) == set(order), f"decisions missing/unexpected: {set(order) ^ set(dec)}"

    records = []
    for wid in order:
        m = m_by[wid]
        a1 = a1_by[wid]
        a2 = a2_by[wid]
        d = d_by.get(wid, {})
        decr = dec[wid]

        obligations = []
        for o in decr["obs"]:
            obligations.append(
                {
                    "obligation_id": o["id"],
                    "evidence_order": o["eo"],
                    "evidence_spans": [{"source": o["src"], "exact_text": o["span"]}],
                    "proposition": o["prop"],
                    "modality": o["mod"],
                    "validity": o["val"],
                    "validity_rule_trace": o["rules"],
                    "alternative_solution_note": "",
                }
            )

        gate_traces = []
        for oid in decr["valid"]:
            g = decr["gates"][oid]
            gate_traces.append(
                {
                    "obligation_id": oid,
                    "MISSING_TRIGGER": g["T"],
                    "MISSING_DOMAIN_BOUNDARY": g["D"],
                    "MISSING_STATE_SPACE": g["S"],
                    "MISSING_API_CONTRACT": g["A"],
                    "rationale": g["r"],
                }
            )

        records.append(
            {
                "workload_id": wid,
                "candidate_id": m["candidate_id"],
                "repository": m["repository"],
                "issue_number": m["issue_number"],
                "authoritative_title_sha256": a1["authoritative_title_sha256"],
                "authoritative_body_sha256": a1["authoritative_body_sha256"],
                "candidate_obligations": obligations,
                "valid_obligation_ids": decr["valid"],
                "valid_obligation_count": len(decr["valid"]),
                "gate_traces": gate_traces,
                "unresolved_outcome_changing_judgments": [],
                "class": decr["class"],
                "class_name": CLASS_NAMES[decr["class"]],
                "decision_branch": BRANCHES[decr["class"]],
                "supporting_material_consulted": "NO",
                "adjudication_note": decr["note"],
                "initial_adjudicator_1_class": d.get("adjudicator_1_class", a1["class"]),
                "initial_adjudicator_2_blind_class": d.get("adjudicator_2_class", a2["class"]),
                "disagreement_dimensions": d.get("disagreement_dimensions", []),
                "resolution_disposition": decr["disp"],
                "resolution_basis": decr["basis"],
            }
        )

    result = {
        "schema_version": 1,
        "resolver_id": "resolver-third-adjudication",
        "instruction_sha256": sha256_bytes(instr),
        "input_manifest_sha256": sha256_bytes(
            committed_bytes(rel(GOLD / "B-ORIGINAL-INPUT-MANIFEST.json"))
        ),
        "adjudicator_1_sha256": sha256_bytes(
            committed_bytes(rel(GOLD / "adjudicator-1" / "INITIAL-ADJUDICATION.json"))
        ),
        "adjudicator_2_sha256": sha256_bytes(
            committed_bytes(rel(GOLD / "adjudicator-2-blind" / "INITIAL-ADJUDICATION.json"))
        ),
        "comparison_sha256": sha256_bytes(
            committed_bytes(rel(GOLD / "PRE-RESOLUTION-COMPARISON-BLIND.json"))
        ),
        "model_experiment_outputs_consulted": "NO",
        "records": records,
    }

    out_path = GOLD / "resolver" / "RESOLUTION-RECORDS.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )
    print("wrote", out_path)

    # --- validation ---
    assert len(records) == 186
    for i, r in enumerate(records):
        assert r["workload_id"] == order[i], "input order violated"
        assert r["class"] in CLASS_NAMES
        assert r["valid_obligation_count"] == len(r["valid_obligation_ids"])
        assert r["valid_obligation_count"] == sum(
            1 for o in r["candidate_obligations"] if o["validity"] == "YES"
        ), f"count mismatch {r['workload_id']}"
        assert r["supporting_material_consulted"] == "NO"
        assert set(r["gate_traces"][j]["obligation_id"] for j in range(len(r["gate_traces"]))) == set(
            r["valid_obligation_ids"]
        )
    counts = {c: sum(1 for r in records if r["class"] == c) for c in "ABCD"}
    assert sum(counts.values()) == 186
    disp = {}
    for r in records:
        disp[r["resolution_disposition"]] = disp.get(r["resolution_disposition"], 0) + 1
    print("class counts:", counts)
    print("disposition counts:", disp)
    print("SHA-256:", sha256_bytes(out_path.read_bytes()))


if __name__ == "__main__":
    main()
