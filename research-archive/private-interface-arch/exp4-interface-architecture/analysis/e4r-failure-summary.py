"""Extract per-cell failure evidence for E4R failed cells (17)."""
import json
from pathlib import Path

RAW = Path(r"%USERPROFILE%\Documents\日常\tmp\e4r-raw\run-01")

rows = []
for path in sorted((RAW / "cells").glob("*.json")):
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec["verifier"].get("ok"):
        continue
    trajectory = rec["trajectory"]
    rows.append({
        "cell_id": rec["cell_id"],
        "termination": rec["termination"],
        "api_turns": (rec.get("metrics") or {}).get("api_turns"),
        "tool_call_count": len(trajectory),
        "tools": [entry["tool"] for entry in trajectory],
        "verifier_reason": rec["verifier"].get("reason"),
        "verifier_output": (rec["verifier"].get("output") or "")[:300],
    })

for row in rows:
    print(json.dumps(row, ensure_ascii=False))
print(f"TOTAL={len(rows)}")
Path(r"%USERPROFILE%\Documents\日常\tmp\e4r-analysis-out").mkdir(
    parents=True, exist_ok=True)
Path(r"%USERPROFILE%\Documents\日常\tmp\e4r-analysis-out"
     r"\E4R-FAILURE-CELLS.json").write_text(
    json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
