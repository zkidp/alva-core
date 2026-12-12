from __future__ import annotations

import json
from pathlib import Path

from recovery_contract import classify_recovery, with_revision


ROOT = Path(__file__).resolve().parent


def main() -> int:
    cases = json.loads((ROOT / "fixtures" / "recovery_cases.json").read_text(encoding="utf-8"))
    rows = []
    for case in cases:
        before = with_revision(case["before"])
        after = with_revision(case["after"])
        outcome = classify_recovery(
            base_revision=case["base_revision"],
            current_state=before,
            resulting_state=after,
            operation=case["operation"],
            legally_replayable=case.get("legally_replayable", True),
        )
        passed = outcome.status.value == case["expected"]
        if "expected_witness" in case:
            passed = passed and outcome.witness_status.value == case["expected_witness"]
        rows.append({"case_id": case["id"], "expected": case["expected"], "actual": outcome.as_dict(), "pass": passed})
    output = {"schema": "alva.rr00.fixture-results.v1", "cases": rows,
              "passed": sum(row["pass"] for row in rows), "total": len(rows),
              "status": "PASS" if all(row["pass"] for row in rows) else "FAIL"}
    target = ROOT.parent / "FIXTURE-RESULTS.json"
    target.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0 if output["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
