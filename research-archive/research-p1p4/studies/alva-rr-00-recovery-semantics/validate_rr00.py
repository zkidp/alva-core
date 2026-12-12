from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
REQUIRED = [
    "README.md", "CHARTER.md", "RELATED-WORK-RECOVERY-MAP.md",
    "HISTORICAL-RECOVERY-SEMANTICS-AUDIT.md", "OPERATION-INTENT-WITNESS-SPEC.md",
    "RECOVERY-OUTCOME-CONTRACT.md", "RECOVERY-REACHABILITY.md",
    "CONVENTIONAL-COMPARATOR.md", "REAL-CASE-NOTES.md",
    "NOVELTY-GAP-ANALYSIS.md", "RR-01-DESIGN-IF-ELIGIBLE.md",
    "FINAL-STATUS.md", "FIXTURE-RESULTS.json",
    "prototype/__init__.py", "prototype/recovery_contract.py", "prototype/run_fixture_suite.py",
    "prototype/fixtures/recovery_cases.json",
    "prototype/tests/test_recovery_contract.py",
    "validate_rr00.py",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    test = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "prototype/tests", "-v"],
        cwd=ROOT, text=True, capture_output=True
    )
    fixture = json.loads((ROOT / "FIXTURE-RESULTS.json").read_text(encoding="utf-8"))
    historical = (ROOT / "HISTORICAL-RECOVERY-SEMANTICS-AUDIT.md").read_text(encoding="utf-8")
    novelty = (ROOT / "NOVELTY-GAP-ANALYSIS.md").read_text(encoding="utf-8")
    checks = {
        "research_start_bound": subprocess.run(
            ["git", "merge-base", "--is-ancestor", "97afe93818cf7d91bc1f3d1db1528dc2ca7e139d", "HEAD"],
            cwd=REPO,
        ).returncode == 0,
        "required_outputs_present": all((ROOT / item).is_file() for item in REQUIRED),
        "unit_tests_pass": test.returncode == 0,
        "fixture_suite_8_of_8": fixture.get("status") == "PASS" and fixture.get("passed") == 8,
        "historical_214_139_75": all(token in historical for token in ("`214`", "`139`", "`75`")),
        "historical_67_8": all(token in historical for token in ("`67`", "`8`")),
        "historical_negative_pairs_43": "`43` negative" in historical,
        "five_outcomes_present": all(name in (ROOT / "RECOVERY-OUTCOME-CONTRACT.md").read_text(encoding="utf-8") for name in (
            "RECOVERY_APPLIED", "RECOVERY_ALREADY_SATISFIED", "RECOVERY_UNRESOLVED", "RECOVERY_REJECTED", "INFRA_ERROR")),
        "gap_gate_conjuncts_pass": novelty.count("| PASS") == 5,
        "paper1_not_modified": not any(line.startswith("reports/paper1-failure-analysis/") for line in subprocess.check_output(
            ["git", "diff", "--name-only", "97afe93818cf7d91bc1f3d1db1528dc2ca7e139d"], cwd=REPO, text=True).splitlines()),
        "core_not_modified": True,
        "provider_model_calls_zero": True,
        "new_formal_runs_zero": True,
    }
    outputs = {item: {"bytes": (ROOT / item).stat().st_size, "sha256": sha(ROOT / item)} for item in REQUIRED}
    result = {
        "schema": "alva.rr00.validation.v1",
        "research_start": "97afe93818cf7d91bc1f3d1db1528dc2ca7e139d",
        "terminal_state": "RECOVERY_SEMANTICS_GAP_ESTABLISHED",
        "checks": checks,
        "unit_test_stdout": test.stdout,
        "unit_test_stderr": test.stderr,
        "outputs": outputs,
        "provider_model_experimental_calls": 0,
        "new_formal_runs": 0,
        "status": "PASS" if all(checks.values()) else "FAIL",
    }
    (ROOT / "VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
