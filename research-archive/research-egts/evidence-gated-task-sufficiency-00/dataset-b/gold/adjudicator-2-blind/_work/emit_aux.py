import json, os

BASE = r"%USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold"
OUTDIR = os.path.join(BASE, "adjudicator-2-blind")
WORK = os.path.join(OUTDIR, "_work")

with open(os.path.join(OUTDIR, "INITIAL-ADJUDICATION.json"), encoding="utf-8") as f:
    data = json.load(f)
records = data["records"]
assert len(records) == 186

lines = []
for r in records:
    gates = {}
    for g in r["gate_traces"]:
        gates[g["obligation_id"]] = {
            k: v for k, v in g.items() if k != "obligation_id"
        }
    lines.append({
        "wid": r["workload_id"],
        "class": r["class"],
        "obligations": r["valid_obligation_ids"],
        "gates": gates,
        "unresolved": r["unresolved_outcome_changing_judgments"],
        "branch": r["decision_branch"],
        "note": r["adjudication_note"],
    })

for part in range(1, 7):
    chunk = lines[(part - 1) * 31: part * 31]
    with open(os.path.join(OUTDIR, f"DECISIONS-PART{part}.jsonl"), "w", encoding="utf-8") as f:
        for line in chunk:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")

print("wrote 6 parts,", sum(1 for _ in open(os.path.join(OUTDIR, "DECISIONS-PART1.jsonl"), encoding="utf-8")) + sum(1 for _ in open(os.path.join(OUTDIR, "DECISIONS-PART2.jsonl"), encoding="utf-8")) + sum(1 for _ in open(os.path.join(OUTDIR, "DECISIONS-PART3.jsonl"), encoding="utf-8")) + sum(1 for _ in open(os.path.join(OUTDIR, "DECISIONS-PART4.jsonl"), encoding="utf-8")) + sum(1 for _ in open(os.path.join(OUTDIR, "DECISIONS-PART5.jsonl"), encoding="utf-8")) + sum(1 for _ in open(os.path.join(OUTDIR, "DECISIONS-PART6.jsonl"), encoding="utf-8")), "lines total")
