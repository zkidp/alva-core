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

def lcs(a, b):
    # longest common substring
    if len(a) > len(b):
        a, b = b, a
    m, n = len(a), len(b)
    best = ""
    row = [0] * (n + 1)
    for i in range(1, m + 1):
        nxt = [0] * (n + 1)
        for j in range(1, n + 1):
            if a[i-1] == b[j-1]:
                nxt[j] = row[j-1] + 1
                if nxt[j] > len(best):
                    best = a[i-nxt[j]:i]
            else:
                nxt[j] = 0
        row = nxt
    return best

for wid, dec in decisions.items():
    title = recs[wid]["authoritative_evidence"]["title"]
    body = recs[wid]["authoritative_evidence"]["body"]
    for c in dec["candidate_obligations"]:
        for idx, sp in enumerate(c["evidence_spans"]):
            txt = sp["exact_text"]
            src = title if sp["source"] == "title" else body
            if txt not in src:
                best = lcs(txt, src)
                print(f"{wid} | {c['obligation_id']} | {idx} | {sp['source']} | LEN={len(best)}")
                print("  SPAN:", txt[:200].replace(chr(10), "\\n"))
                print("  LCS :", best[:200].replace(chr(10), "\\n"))
