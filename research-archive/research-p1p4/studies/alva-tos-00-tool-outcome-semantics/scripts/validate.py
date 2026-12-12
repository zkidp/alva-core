"""Fail-closed validation for the TOS-00 deliverable."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT.parent.parent
CORPUS = Path(r"%USERPROFILE%\Desktop\alva-repos\_tos00-corpus")
EXPECTED = {
    "OpenHands": "82203bb1011cdf0e6eb318a32111806a6f6f734a",
    "mini-swe-agent": "04d809ceab9df28f9adaed044884180159172930",
    "swe-agent": "3ea751c087f32b16e039a2233dd6eefecef325d5",
    "cline": "82b8e1fa0471f728e3d9540fd19aa063e2049497",
    "goose": "426967db215b923d75f7b94a4a69d82c74a2b0f9",
    "aider": "5dc9490bb35f9729ef2c95d00a19ccd30c26339c",
}
REQUIRED = [
    "CHARTER.md", "CORPUS.md", "SEMANTIC-TAXONOMY.md", "STATIC-AUDIT.json",
    "EXECUTABLE-FIXTURES.json", "TOOL-OUTCOME-BENCHMARK.json", "RR-MAPPING.md",
    "CROSS-FRAMEWORK-ANALYSIS.md", "RELATED-WORK.md", "NOVELTY-VALUE-GATE.md",
    "TOS-01-DESIGN-IF-ELIGIBLE.md", "FINAL-STATUS.md",
]


def head(path: Path) -> str:
    return subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], check=True, text=True, capture_output=True).stdout.strip()


checks = []
def check(name: str, condition: bool, detail) -> None:
    checks.append({"name": name, "status": "PASS" if condition else "FAIL", "detail": detail})


for name in REQUIRED:
    check(f"required:{name}", (ROOT / name).is_file(), name)
for dirname, expected in EXPECTED.items():
    actual = head(CORPUS / dirname)
    check(f"commit:{dirname}", actual == expected, actual)

audit = json.loads((ROOT / "STATIC-AUDIT.json").read_text(encoding="utf-8"))
bench = json.loads((ROOT / "TOOL-OUTCOME-BENCHMARK.json").read_text(encoding="utf-8"))
fixtures = json.loads((ROOT / "EXECUTABLE-FIXTURES.json").read_text(encoding="utf-8"))
check("framework-count", audit["framework_count"] == 6, audit["framework_count"])
check("tool-count", audit["tool_count"] == 16, audit["tool_count"])
check("fixture-count", fixtures["fixture_count"] == 20 == len(bench["cases"]), len(bench["cases"]))
check("goose-native-tests", fixtures["supplemental_native_test"]["passed"] == 16 and fixtures["supplemental_native_test"]["failed"] == 0, fixtures["supplemental_native_test"])
check("strict-false-success", bench["counts"]["false_request_success"] == 0, bench["counts"]["false_request_success"])
check("ambiguity-rows", bench["counts"]["outcome_ambiguity_fixture_rows"] == 6, bench["counts"]["outcome_ambiguity_fixture_rows"])
check("zero-model-calls", audit["provider_model_calls"] == 0 and audit["new_agent_runs"] == 0, {"provider_model_calls": 0, "new_agent_runs": 0})
check("terminal-disposition", "ECOSYSTEM_OUTCOME_SEMANTICS_GAP" in (ROOT / "FINAL-STATUS.md").read_text(encoding="utf-8"), "ECOSYSTEM_OUTCOME_SEMANTICS_GAP")

hashes = {}
for path in sorted(ROOT.rglob("*")):
    if path.is_file() and path.name != "VALIDATION.json" and "__pycache__" not in path.parts:
        hashes[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()

result = {
    "schema": "alva.tos00.validation.v1",
    "start_commit": "2b73cf115cd68785a08e1411316eb8d25b634a94",
    "checks": checks,
    "status": "PASS" if all(x["status"] == "PASS" for x in checks) else "FAIL",
    "artifact_sha256": hashes,
    "provider_model_calls": 0,
    "input_token_calls": 0,
    "new_scientific_agent_runs": 0,
}
(ROOT / "VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"status": result["status"], "checks": len(checks), "artifacts": len(hashes)}))
raise SystemExit(0 if result["status"] == "PASS" else 1)
