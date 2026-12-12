#!/usr/bin/env python3
"""Independent fail-closed validation of the frozen SS2 G1 binding."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from ss2_accounting_adapter import AccountingHold, normalize_usage
from ss2_execution_harness import HarnessHold, arm_contract, render_task_prompt, transactional_text_patch
from ss2_g1_components import FORBIDDEN_GENERATOR_INPUTS, G1Hold, generate_repair_closure, normalized_atom_multiset, parse_plain, parse_structured


ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent
G1 = ROOT / "g1"
REPO = STUDY.parents[1]
BINARY = Path("%USERPROFILE%/Documents/日常/.private/ss2-g1/bin/alva")
EXPECTED_BINARY = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(name: str, condition: bool, checks: dict[str, bool], failures: list[str]) -> None:
    checks[name] = bool(condition)
    if not condition:
        failures.append(name)


freeze = json.loads((G1 / "SS2-G1-FREEZE.json").read_text(encoding="utf-8"))
audit = json.loads((G1 / "SS2-G1-MECHANICAL-AUDIT.json").read_text(encoding="utf-8"))
rehearsal = json.loads((G1 / "SS2-G1-REHEARSAL-DIAGNOSTICS.json").read_text(encoding="utf-8"))
manifest = json.loads((G1 / "SS2-REPAIR-CLOSURE-ALLOWED-INPUT-MANIFEST.json").read_text(encoding="utf-8"))
profiles = json.loads((G1 / "SS2-ARM-RUNTIME-PROFILES.json").read_text(encoding="utf-8"))
checks: dict[str, bool] = {}
failures: list[str] = []

hash_ok = True
for relative, expected in freeze["artifact_raw_sha256"].items():
    path = STUDY / relative
    hash_ok &= path.is_file() and sha(path) == expected
check("raw_sha256_manifest", hash_ok and freeze["artifact_count"] == len(freeze["artifact_raw_sha256"]), checks, failures)
check("core_and_binary_binding", freeze["core_commit"] == "c4bcfb8c092a2e54736b7d7955a63e5dc2d72566" and freeze["source_archive_sha256"] == "16c7f6b4561c66b6cd9eed0a2139198373d676f16d27f6b8610bf8e8e8915ebd" and BINARY.is_file() and sha(BINARY) == EXPECTED_BINARY, checks, failures)
version = subprocess.run(["wsl", "bash", "-lc", "/mnt/c/Users/85274/Documents/日常/.private/ss2-g1/bin/alva --version"], capture_output=True, text=True, timeout=30)
check("binary_version", version.returncode == 0 and version.stdout.strip() == "alva 0.14.1-preview.2", checks, failures)

same_origin = atom_equal = repair_limited = True
for row in rehearsal["diagnostics"]:
    folder = G1 / "rehearsal" / row["diagnostic_id"]
    plain_obj = parse_plain((folder / "P.txt").read_text(encoding="utf-8"))
    structured_obj = parse_structured((folder / "S.json").read_bytes())
    repair = json.loads((folder / "R.json").read_text(encoding="utf-8"))
    same_origin &= plain_obj == structured_obj == repair["diagnostic"] == row["diagnostic"]
    atom_equal &= normalized_atom_multiset(plain_obj) == normalized_atom_multiset(structured_obj)
    repair_limited &= set(repair) == {"diagnostic", "repair_closure"} and set(repair["repair_closure"]) == {"root_cause", "affected_sites", "dependency_order", "estimated_propagation_scope"}
check("same_diagnostic_object_origin", same_origin, checks, failures)
check("plain_structured_atom_multiset_equivalence", atom_equal, checks, failures)
check("repair_closure_additive_only", repair_limited, checks, failures)

deny_ok = manifest["default"] == "DENY" and manifest["network"] == "DENY" and manifest["mutation"] == "DENY"
row = rehearsal["diagnostics"][0]
base = {key: row[key] for key in ("program_state", "compiler_graphs", "diagnostic", "public_config")}
for forbidden in FORBIDDEN_GENERATOR_INPUTS | {"unknown_input"}:
    try:
        generate_repair_closure(base | {forbidden: {}}, [])
        deny_ok = False
    except G1Hold:
        pass
check("generator_deny_by_default", deny_ok, checks, failures)

contracts = [arm_contract(arm) for arm in ("P", "S", "R")]
invariants = ("mutation_capabilities", "automatic_mutation", "transaction_lifecycle", "check_path", "verifier_path", "termination_rule")
check("arm_mutation_and_transaction_invariance", all(len({json.dumps(c[key], sort_keys=True) for c in contracts}) == 1 for key in invariants) and profiles["common"]["automatic_mutation"] is False, checks, failures)
automatic_denied = False
try:
    transactional_text_patch(Path.cwd(), "unused", "a", "b", agent_invoked=False, check=lambda _: True)
except HarnessHold:
    automatic_denied = True
check("no_automatic_mutation", automatic_denied, checks, failures)

accounting_ok = normalize_usage({"input_tokens": 7, "output_tokens": 3, "total_tokens": 10})["provider_total_tokens"] == 10
for bad in ({}, {"input_tokens": 7, "output_tokens": 3, "total_tokens": 11}):
    try:
        normalize_usage(bad); accounting_ok = False
    except AccountingHold:
        pass
check("provider_accounting_fail_closed", accounting_ok, checks, failures)

prompt = (G1 / "SS2-TASK-ENVELOPE-TEMPLATE.txt").read_text(encoding="utf-8")
rendered = render_task_prompt(prompt, {"TASK_ID": "T", "STRATUM": "S", "TASK_STATEMENT": "X", "WORKSPACE_ROOT": "/w", "PROJECT_MANIFEST": "m", "DIAGNOSTIC_PAYLOAD": "d"})
environment = json.loads((G1 / "SS2-EXECUTION-ENVIRONMENT-LOCK.json").read_text(encoding="utf-8"))
check("environment_and_prompts_frozen", environment["status"] == "FROZEN" and "{{" not in rendered and (G1 / "SS2-SYSTEM-PROMPT.txt").is_file(), checks, failures)

tests = subprocess.run([sys.executable, "-m", "unittest", "-v", "test_ss2_g1.py"], cwd=ROOT, capture_output=True, text=True)
check("unit_tests", tests.returncode == 0, checks, failures)
check("mechanical_audit", audit["status"] == "PASS" and all(audit["checks"].values()), checks, failures)
check("model_calls_zero", freeze["model_calls"] == 0 and audit["model_calls"] == 0 and rehearsal["candidate_scientific_content"] == 0, checks, failures)

result = {
    "schema_version": "ss2-g1-validation-v1",
    "status": "PASS" if not failures else "HOLD_SS2_G1_VALIDATION_FAILURE",
    "validated_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip(),
    "freeze_raw_sha256": sha(G1 / "SS2-G1-FREEZE.json"),
    "checks": checks,
    "passed": sum(checks.values()), "total": len(checks), "failures": failures,
    "diagnostic_count": rehearsal["diagnostic_count"],
    "candidate_scientific_content": 0, "model_calls": 0,
    "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED",
}
(G1 / "SS2-G1-VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps(result, indent=2, sort_keys=True))
raise SystemExit(0 if not failures else 1)
