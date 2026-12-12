#!/usr/bin/env python3
"""Validate a Dataset B B-original resolution-records file.

Fixed (2026-08-25): the previous version ignored its file argument and
always validated the OLD superseded resolver record, printing that
record's aggregate/hash regardless of input — which both failed to
validate the submitted file and leaked the superseded aggregate to any
executor instructed to run it.

This version validates the file passed as the argument and prints values
DERIVED FROM THAT FILE ONLY. It takes no other input; it reads the frozen
manifest / adjudication records / comparison as reference.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]
REPO = GOLD.parents[2]

ALLOWED_STATES = {"DETERMINATE_YES", "DETERMINATE_NO", "NOT_APPLICABLE", "UNRESOLVED"}
ALLOWED_DISP = {
    "ADOPT_ADJUDICATOR_1",
    "ADOPT_ADJUDICATOR_2_BLIND",
    "THIRD_SYNTHESIS",
}


def committed_bytes(rel: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
        check=True,
    ).stdout


def rel(p: Path) -> str:
    return str(p.relative_to(REPO)).replace("\\", "/")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().upper()


def gate_state(value):
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return value.get("state", "")
    return ""


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: validate_resolution.py <RESOLUTION-RECORDS.json>")
        return 2
    target = Path(sys.argv[1]).resolve()
    try:
        res_bytes = target.read_bytes()
        res = json.loads(res_bytes.decode("utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print("validation=FAIL")
        print(f" - cannot parse input: {exc}")
        return 1
    if not isinstance(res, dict) or "records" not in res:
        print("validation=FAIL")
        print(" - input is not a resolution-records object (no 'records')")
        return 1
    manifest = json.loads(
        (GOLD / "B-ORIGINAL-INPUT-MANIFEST.json").read_text(encoding="utf-8")
    )
    comp = json.loads(
        (GOLD / "PRE-RESOLUTION-COMPARISON-BLIND.json").read_text(encoding="utf-8")
    )
    adj1 = json.loads(
        (GOLD / "adjudicator-1" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8")
    )
    adj2 = json.loads(
        (GOLD / "adjudicator-2-blind" / "INITIAL-ADJUDICATION.json").read_text(encoding="utf-8")
    )

    errors = []

    expected_pins = {
        "instruction_sha256": sha(
            (GOLD / "B-ORIGINAL-THIRD-ADJUDICATION-INSTRUCTIONS.md").read_bytes()
        ),
        "input_manifest_sha256": sha(
            committed_bytes(rel(GOLD / "B-ORIGINAL-INPUT-MANIFEST.json"))
        ),
        "adjudicator_1_sha256": sha(
            committed_bytes(rel(GOLD / "adjudicator-1" / "INITIAL-ADJUDICATION.json"))
        ),
        "adjudicator_2_sha256": sha(
            committed_bytes(rel(GOLD / "adjudicator-2-blind" / "INITIAL-ADJUDICATION.json"))
        ),
        "comparison_sha256": sha(
            committed_bytes(rel(GOLD / "PRE-RESOLUTION-COMPARISON-BLIND.json"))
        ),
    }
    PACKAGE_COPY_ADJ2 = "5DB9843CB318E247471B4D55FD2A26A402EFD872DE9F7F8B6F6F663285C662E4"
    for k, v in expected_pins.items():
        got = (res.get(k) or "").upper()
        accepted = {v}
        if k == "adjudicator_2_sha256":
            # line-ending variant: executor hashing the package copy (CRLF
            # working tree) yields this value; committed bytes yield v.
            accepted.add(PACKAGE_COPY_ADJ2)
        if got not in accepted:
            errors.append(f"{k}: {res.get(k)} not in accepted identities")
    if res.get("schema_version") != 1:
        errors.append("schema_version != 1")
    if res.get("model_experiment_outputs_consulted") != "NO":
        errors.append("model_experiment_outputs_consulted != NO")

    m_by = {r["workload_id"]: r for r in manifest["records"]}
    d_by = {d["workload_id"]: d for d in comp["disagreements"]}
    a1_by = {r["workload_id"]: r for r in adj1["records"]}
    a2_by = {r["workload_id"]: r for r in adj2["records"]}
    order = sorted(m_by.keys())

    records = res["records"]
    if len(records) != 186:
        errors.append(f"record count {len(records)} != 186")
    for i, r in enumerate(records):
        wid = order[i]
        if r["workload_id"] != wid:
            errors.append(f"[{i}] order: {r['workload_id']} != {wid}")
        m = m_by[wid]
        d = d_by.get(wid, {})
        if r["candidate_id"] != m["candidate_id"]:
            errors.append(f"{wid} candidate_id mismatch")
        if r["repository"] != m["repository"] or r["issue_number"] != m["issue_number"]:
            errors.append(f"{wid} identity mismatch")
        if r["class"] not in "ABCD":
            errors.append(f"{wid} bad class")
        if r["supporting_material_consulted"] != "NO":
            errors.append(f"{wid} supporting_material_consulted != NO")
        if r["valid_obligation_count"] != len(r["valid_obligation_ids"]):
            errors.append(f"{wid} count vs ids")
        if r["valid_obligation_count"] != sum(
            1 for o in r["candidate_obligations"] if o["validity"] == "YES"
        ):
            errors.append(f"{wid} count vs YES obligations")
        if r["resolution_disposition"] not in ALLOWED_DISP:
            errors.append(f"{wid} bad disposition")
        if r.get("initial_adjudicator_1_class") != d.get(
            "adjudicator_1_class", a1_by[wid]["class"]
        ) or r.get("initial_adjudicator_2_blind_class") != d.get(
            "adjudicator_2_class", a2_by[wid]["class"]
        ):
            errors.append(f"{wid} initial class mismatch")
        if r.get("disagreement_dimensions") != d.get("disagreement_dimensions", []):
            errors.append(f"{wid} disagreement dimensions mismatch")
        for g in r["gate_traces"]:
            if g["obligation_id"] not in r["valid_obligation_ids"]:
                errors.append(f"{wid} gate for invalid obligation {g['obligation_id']}")
            for lbl in (
                "MISSING_TRIGGER",
                "MISSING_DOMAIN_BOUNDARY",
                "MISSING_STATE_SPACE",
                "MISSING_API_CONTRACT",
            ):
                if gate_state(g.get(lbl)) not in ALLOWED_STATES:
                    errors.append(f"{wid} bad gate state {gate_state(g.get(lbl))}")
        if set(g["obligation_id"] for g in r["gate_traces"]) != set(
            r["valid_obligation_ids"]
        ):
            errors.append(f"{wid} gate coverage mismatch")

    counts = {c: sum(1 for r in records if r["class"] == c) for c in "ABCD"}
    if sum(counts.values()) != 186:
        errors.append("class counts do not sum to 186")

    if errors:
        print("validation=FAIL")
        for e in errors[:50]:
            print(" -", e)
        return 1
    print("validation=PASS")
    print("records=186")
    print("counts=" + json.dumps(counts))
    print("sha256=" + sha(res_bytes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
