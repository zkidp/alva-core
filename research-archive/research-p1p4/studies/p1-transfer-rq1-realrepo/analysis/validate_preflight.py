"""Validate the fail-closed P1 transfer preflight package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REQUIRED = [
    "CHARTER.md",
    "environment/DEPENDENCY-BINDINGS.json",
    "environment/HOST-BINDING.md",
    "environment/OPENAI-CANARY.json",
    "environment/DEEPSEEK-CANARY.json",
    "environment/DEEPSEEK-CANARY-INCIDENT-01.json",
    "environment/DEEPSEEK-CANARY-INCIDENT-02.json",
    "environment/MODAL-BINDING.json",
    "environment/MODAL-CANARY.json",
    "environment/MODAL-RESUME-AUDIT-01.json",
    "environment/MODAL-RESUME-AUDIT-02.json",
    "environment/NAS-DISCOVERY.json",
    "protocol/PROTOCOL.md",
    "protocol/DEEPSEEK-V41-AMENDMENT.md",
    "protocol/MODAL-BACKEND-AMENDMENT.md",
    "protocol/LINUX-NAS-BACKEND-AMENDMENT.md",
    "protocol/PREFLIGHT-GATES.json",
    "PAPER1-INTEGRATION-RECOMMENDATION.md",
    "FINAL-STATUS.md",
]

checks = []
for name in REQUIRED:
    checks.append({"name": f"required:{name}", "status": "PASS" if (ROOT / name).is_file() else "FAIL"})

gates = json.loads((ROOT / "protocol/PREFLIGHT-GATES.json").read_text(encoding="utf-8"))
deps = json.loads((ROOT / "environment/DEPENDENCY-BINDINGS.json").read_text(encoding="utf-8"))
final = (ROOT / "FINAL-STATUS.md").read_text(encoding="utf-8")
checks.extend([
    {"name": "exact-start", "status": "PASS" if deps["research_start"] == "2dffd2745bd9fe8017928028e13544b70c5b3325" else "FAIL"},
    {"name": "deepseek-model-binding", "status": "PASS" if gates["second_provider_exact_model_id"] == "deepseek-flash" and gates["second_provider_resolved_model_version"] == "DeepSeek-V4.1-Flash" else "FAIL"},
    {"name": "openai-canary-pass", "status": "PASS" if gates["openai_canary_status"] == "PASS" and gates["openai_returned_model_id"] == "gpt-5.6-luna" else "FAIL"},
    {"name": "deepseek-canary-pass", "status": "PASS" if gates["second_provider_credential_available"] and gates["second_provider_canary_status"] == "PASS" and gates["second_provider_returned_model_id"] == "deepseek-flash" else "FAIL"},
    {"name": "docker-capacity-history-preserved", "status": "PASS" if not gates["candidate_remote_storage_gate_pass"] and gates["candidate_remote_free_storage_bytes"] < 120_000_000_000 else "FAIL"},
    {"name": "docker-capacity-superseded", "status": "PASS" if gates["docker_capacity_blocker_superseded_by_modal"] else "FAIL"},
    {"name": "modal-credential-unavailable", "status": "PASS" if not gates["modal_credential_available"] and not gates["modal_canary_executed"] else "FAIL"},
    {"name": "modal-history-preserved", "status": "PASS" if gates["modal_backend_superseded_by_linux_nas"] and not gates["modal_credential_available"] else "FAIL"},
    {"name": "nas-discovery", "status": "PASS" if gates["nas_reachable"] and gates["nas_smb_tools_installed"] and gates["docker_root_remains_local"] else "FAIL"},
    {"name": "nas-ready", "status": "PASS" if gates["nas_credential_available"] and gates["nas_mounted"] else "FAIL"},
    {"name": "development-checkpoint", "status": "PASS" if gates["terminal"] is None and gates["blocker"] is None and "DEVELOPMENT_IN_PROGRESS" in final else "FAIL"},
    {"name": "qualification-complete", "status": "PASS" if gates["qualified_tasks"] == 12 and gates["qualification_evaluations_passed"] == 48 else "FAIL"},
    {"name": "zero-scientific-sessions", "status": "PASS" if gates["scientific_sessions"] == 0 else "FAIL"},
    {"name": "provider-call-accounting", "status": "PASS" if gates["provider_model_calls"] == 7 and deps["provider_model_calls"] == 7 and gates["scientific_provider_calls"] == 0 else "FAIL"},
    {"name": "no-formal-population", "status": "PASS" if not gates["formal_population_frozen"] else "FAIL"},
    {"name": "no-formal-schedule", "status": "PASS" if not gates["formal_schedule_frozen"] else "FAIL"},
    {"name": "no-outcome-claims", "status": "PASS" if "No Paper 1 integration is supported" in (ROOT / "PAPER1-INTEGRATION-RECOMMENDATION.md").read_text(encoding="utf-8") else "FAIL"},
])

hashes = {}
for path in sorted(ROOT.rglob("*")):
    if path.is_file() and path.name not in {"VALIDATION.json", "HASH-MANIFEST.json"} and "__pycache__" not in path.parts:
        hashes[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()

status = "PASS" if all(row["status"] == "PASS" for row in checks) else "FAIL"
manifest = {
    "schema": "alva.p1transfer.hash-manifest.v1",
    "scope": "DEVELOPMENT_CHECKPOINT_NOT_FORMAL_FREEZE",
    "artifact_sha256": hashes,
}
(ROOT / "artifact").mkdir(exist_ok=True)
(ROOT / "artifact/HASH-MANIFEST.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
validation = {
    "schema": "alva.p1transfer.validation.v1",
    "status": status,
    "checks": checks,
    "provider_model_calls": 7,
    "non_scientific_provider_calls": 7,
    "scientific_provider_calls": 0,
    "input_token_calls": 0,
    "scientific_sessions": 0,
    "formal_execution_started": False,
}
(ROOT / "VALIDATION.json").write_text(json.dumps(validation, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"status": status, "checks": len(checks), "artifacts": len(hashes)}))
raise SystemExit(0 if status == "PASS" else 1)
