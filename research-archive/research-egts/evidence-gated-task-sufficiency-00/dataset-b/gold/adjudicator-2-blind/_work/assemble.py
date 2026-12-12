import json, sys, hashlib, os

BASE = r"%USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold"
MANIFEST = os.path.join(BASE, "blind-package", "B-ORIGINAL-INPUT-MANIFEST.json")
WORK = os.path.join(BASE, "adjudicator-2-blind", "_work")
OUT = os.path.join(BASE, "adjudicator-2-blind", "INITIAL-ADJUDICATION.json")

with open(MANIFEST, encoding="utf-8") as f:
    manifest = json.load(f)
recs = manifest["records"]
assert len(recs) == 186

decisions = {}
for fn in sorted(os.listdir(WORK)):
    if not fn.endswith(".json") or fn == "assemble.py":
        continue
    with open(os.path.join(WORK, fn), encoding="utf-8") as f:
        d = json.load(f)
    for wid, val in d.items():
        assert wid not in decisions, f"duplicate {wid}"
        decisions[wid] = val

assert set(decisions.keys()) == {r["workload_id"] for r in recs}, "missing decisions"

def class_from_gates(gates):
    if not gates:
        return None
    yes = any(g[k]["label"] == "DETERMINATE_YES" for g in gates for k in g if k != "obligation_id")
    unresolved = any(g[k]["label"] == "UNRESOLVED" for g in gates for k in g if k != "obligation_id")
    if yes:
        return "C"
    if unresolved:
        return "D"
    return "B"

errors = []
records_out = []
CLASS_NAMES = {
    "A": "NO_VALID_SEMANTIC_OBLIGATION",
    "B": "VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED",
    "C": "BOUNDARY_BLOCKED_QUALIFYING",
    "D": "UNRESOLVED",
}
for r in recs:
    wid = r["workload_id"]
    ev = r["authoritative_evidence"]
    dec = decisions[wid]
    cand = dec["candidate_obligations"]
    valid_ids = dec["valid_obligation_ids"]
    gates = dec["gate_traces"]
    cls = dec["class"]
    note = dec.get("adjudication_note", "")

    # validity/count consistency
    if len(valid_ids) != dec["valid_obligation_count"]:
        errors.append(f"{wid}: valid_obligation_count mismatch")
    if len(gates) != len(valid_ids):
        errors.append(f"{wid}: gate_traces count {len(gates)} != valid count {len(valid_ids)}")
    gate_ids = [g["obligation_id"] for g in gates]
    if gate_ids != valid_ids:
        errors.append(f"{wid}: gate obligation ids {gate_ids} != valid ids {valid_ids}")
    valid_set = set(valid_ids)
    cand_ids = [c["obligation_id"] for c in cand]
    if len(cand_ids) != len(set(cand_ids)):
        errors.append(f"{wid}: duplicate candidate obligation ids")
    for c in cand:
        if c["validity"] == "YES" and c["obligation_id"] not in valid_set:
            errors.append(f"{wid}: {c['obligation_id']} YES but not in valid ids")
        if c["validity"] != "YES" and c["obligation_id"] in valid_set:
            errors.append(f"{wid}: {c['obligation_id']} in valid ids but validity={c['validity']}")

    # class coherence
    expected = class_from_gates(gates)
    if len(valid_ids) == 0:
        expected = "A"
    if expected != cls:
        errors.append(f"{wid}: class {cls} but gates imply {expected}")

    # unresolved judgments listing
    unresolved = []
    for g in gates:
        for k in ("MISSING_TRIGGER", "MISSING_DOMAIN_BOUNDARY", "MISSING_STATE_SPACE", "MISSING_API_CONTRACT"):
            if g[k]["label"] == "UNRESOLVED":
                unresolved.append(f"{wid}-{g['obligation_id']}:{k}=UNRESOLVED")
    if unresolved != dec.get("unresolved_outcome_changing_judgments", []):
        errors.append(f"{wid}: unresolved judgments list mismatch {unresolved} vs {dec.get('unresolved_outcome_changing_judgments', [])}")

    gate_traces_out = []
    for g in gates:
        gate_traces_out.append({
            "obligation_id": g["obligation_id"],
            "MISSING_TRIGGER": g["MISSING_TRIGGER"]["label"],
            "MISSING_DOMAIN_BOUNDARY": g["MISSING_DOMAIN_BOUNDARY"]["label"],
            "MISSING_STATE_SPACE": g["MISSING_STATE_SPACE"]["label"],
            "MISSING_API_CONTRACT": g["MISSING_API_CONTRACT"]["label"],
            "rationale": {
                "MISSING_TRIGGER": g["MISSING_TRIGGER"]["rationale"],
                "MISSING_DOMAIN_BOUNDARY": g["MISSING_DOMAIN_BOUNDARY"]["rationale"],
                "MISSING_STATE_SPACE": g["MISSING_STATE_SPACE"]["rationale"],
                "MISSING_API_CONTRACT": g["MISSING_API_CONTRACT"]["rationale"],
            },
        })

    records_out.append({
        "workload_id": wid,
        "candidate_id": r["candidate_id"],
        "repository": r["repository"],
        "issue_number": r["issue_number"],
        "authoritative_title_sha256": ev["title_sha256"],
        "authoritative_body_sha256": ev["body_sha256"],
        "candidate_obligations": cand,
        "valid_obligation_ids": valid_ids,
        "valid_obligation_count": dec["valid_obligation_count"],
        "gate_traces": gate_traces_out,
        "unresolved_outcome_changing_judgments": dec.get("unresolved_outcome_changing_judgments", []),
        "class": cls,
        "class_name": CLASS_NAMES[cls],
        "decision_branch": dec["decision_branch"],
        "supporting_material_consulted": "NO",
        "adjudication_note": note,
    })

if errors:
    print("CONSISTENCY ERRORS:")
    for e in errors:
        print(" -", e)
    sys.exit(1)

out = {
    "schema_version": 1,
    "adjudicator_id": "adjudicator-2-blind",
    "instruction_sha256": "de02d282e563979edb60bc2b37ad5388b22eb6c078a7b173acac916d430df83a",
    "input_manifest_sha256": "b80054ffa74eabf706b9e9c3d0d3e1c83663f16b814f1fb250e0baac830830bf",
    "independence_attestation": True,
    "model_experiment_outputs_consulted": "NO",
    "records": records_out,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

from collections import Counter
cc = Counter(rr["class"] for rr in records_out)
total_valid = sum(rr["valid_obligation_count"] for rr in records_out)
print("WROTE", OUT)
print("classes", dict(cc))
print("total_valid", total_valid)
print("records", len(records_out))
