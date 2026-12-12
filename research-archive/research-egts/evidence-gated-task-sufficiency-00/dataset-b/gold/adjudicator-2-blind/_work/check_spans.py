import json, os

BASE = r"%USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold"
MANIFEST = os.path.join(BASE, "blind-package", "B-ORIGINAL-INPUT-MANIFEST.json")
WORK = os.path.join(BASE, "adjudicator-2-blind", "_work")

with open(MANIFEST, encoding="utf-8") as f:
    manifest = json.load(f)
recs = {r["workload_id"]: r for r in manifest["records"]}

decisions = {}
for fn in sorted(os.listdir(WORK)):
    if not fn.endswith(".json") or fn == "assemble.py":
        continue
    with open(os.path.join(WORK, fn), encoding="utf-8") as f:
        d = json.load(f)
    decisions.update(d)

bad = []
for wid, dec in decisions.items():
    title = recs[wid]["authoritative_evidence"]["title"]
    body = recs[wid]["authoritative_evidence"]["body"]
    for c in dec["candidate_obligations"]:
        for idx, sp in enumerate(c["evidence_spans"]):
            txt = sp["exact_text"]
            src = title if sp["source"] == "title" else body
            if txt not in src:
                bad.append((wid, c["obligation_id"], idx, sp["source"], txt[:160]))

print("BAD SPANS:", len(bad))
for b in bad:
    print(" | ".join(str(x) for x in b))
