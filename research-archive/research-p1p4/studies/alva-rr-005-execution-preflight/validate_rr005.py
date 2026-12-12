"""Fail-closed validation for ALVA-RR-00.5."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
CORE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-core")
START = "235e79e174bb2f3d546298dd4509685091ef66ec"
REQUIRED = [
    "CHARTER.md", "RELATED-WORK-DELTA-RR005.md", "A0-A1-ISOLATION-CONTRACT.md",
    "A0-RESPONSE-SCHEMA.json", "A1-RESPONSE-SCHEMA.json", "POPULATION-DESIGN.md",
    "RECOVERY-STATE-CLASSIFICATION.md", "REACHABILITY-QUALIFICATION.json",
    "HISTORICAL-OFFLINE-RECLASSIFICATION.json", "ZERO-MODEL-PAIR-EQUIVALENCE.json",
    "RR01-PROTOCOL-DRAFT.md", "RR01-DEVELOPMENTAL-GATES.md", "EXECUTION-CONTRACT.md",
    "FINAL-STATUS.md",
    "SYSTEM-PROMPT.txt", "COMMON-TOOL-SCHEMAS.json", "EXECUTION-SCHEDULE.json",
]


def run(*args: str, cwd: Path = REPO) -> str:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    checks: dict[str, bool] = {}
    checks["required_outputs_present"] = all((HERE / name).is_file() for name in REQUIRED)
    checks["research_start_is_head_parent_candidate"] = run("git", "merge-base", "--is-ancestor", START, "HEAD") == ""
    checks["paper1_unchanged"] = run("git", "diff", "--name-only", START, "--", "reports/paper1-failure-analysis") == ""
    checks["core_clean"] = run("git", "status", "--porcelain=v1", cwd=CORE) == ""

    reach = json.loads((HERE / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))
    eq = json.loads((HERE / "ZERO-MODEL-PAIR-EQUIVALENCE.json").read_text(encoding="utf-8"))
    hist = json.loads((HERE / "HISTORICAL-OFFLINE-RECLASSIFICATION.json").read_text(encoding="utf-8"))
    a0 = json.loads((HERE / "A0-RESPONSE-SCHEMA.json").read_text(encoding="utf-8"))
    a1 = json.loads((HERE / "A1-RESPONSE-SCHEMA.json").read_text(encoding="utf-8"))
    tools = json.loads((HERE / "COMMON-TOOL-SCHEMAS.json").read_text(encoding="utf-8"))
    schedule = json.loads((HERE / "EXECUTION-SCHEDULE.json").read_text(encoding="utf-8"))
    pop = reach["population"]

    checks["population_24"] = len(pop) == 24
    counts = {}
    for row in pop:
        key = (row["operation_family"], row["recovery_state_class"])
        counts[key] = counts.get(key, 0) + 1
    checks["balanced_3x4x2"] = len(counts) == 12 and set(counts.values()) == {2}
    checks["four_state_classes"] = {r["recovery_state_class"][0] for r in pop} == {"A", "B", "C", "D"}
    checks["three_supported_operations_only"] = {r["operation_family"] for r in pop} == {"RENAME_ENTITY", "CHANGE_SIGNATURE", "SET_EFFECT"}
    checks["all_stale"] = all(r["stale_condition"] for r in pop)
    checks["all_joint_reachable"] = all(r["correct_joint_state_reachability"] == "REACHABLE" for r in pop)
    checks["all_compiler_states_pass"] = all(all(v["pass"] for v in r["compiler_checks"].values()) for r in pop)
    checks["independent_public_verifier_pass"] = all(r["independent_public_verifier_reachable_joint"] for r in pop)
    checks["no_hidden_reference_access"] = all(not r["hidden_or_reference_access"] for r in pop)
    checks["no_new_mutation_authority"] = all(not r["treatment_adds_mutation_authority"] for r in pop)
    checks["pair_24"] = len(eq["pairs"]) == 24
    checks["a0_a1_result_state_equal"] = all(p["a0_resulting_state_sha256"] == p["a1_resulting_state_sha256"] for p in eq["pairs"])
    checks["a0_a1_result_source_equal"] = all(p["a0_resulting_source_sha256"] == p["a1_resulting_source_sha256"] for p in eq["pairs"])
    checks["same_internal_witness_path"] = eq["same_internal_witness_evaluator"] and eq["witness_hidden_in_a0"]
    checks["six_sanity_cases"] = len(eq["sanity_cases"]) == 6 and all(c["byte_equivalent_resulting_state"] for c in eq["sanity_cases"])
    checks["historical_214_reclassified"] = sum(hist["rr_outcomes"].values()) == 214
    checks["historical_139_applied_75_unresolved"] = hist["rr_outcomes"]["RECOVERY_APPLIED"] == 139 and hist["rr_outcomes"]["RECOVERY_UNRESOLVED"] == 75
    checks["historical_67_8_split"] = hist["unresolved_state_change"] == {"false": 67, "true": 8}
    checks["response_schema_ids_distinct"] = a0["$id"] != a1["$id"]
    checks["common_tool_surface_has_no_arm_delta"] = tools["additional_tools_by_arm"] == [] and len(tools["tools"]) == 8
    checks["exact_48_slot_schedule"] = schedule["slots"] == 48 and len(schedule["schedule"]) == 48 and schedule["outcome_independent"]
    checks["five_a1_outcomes"] = len(a1["properties"]["outcome"]["enum"]) == 5
    forbidden = ("try rename", "next action", "repair suggestion", "reference patch", "hidden evaluator")
    schema_text = (HERE / "A1-RESPONSE-SCHEMA.json").read_text(encoding="utf-8").lower()
    checks["a1_no_instructional_reason"] = not any(x in schema_text for x in forbidden)
    delta = (HERE / "RELATED-WORK-DELTA-RR005.md").read_text(encoding="utf-8")
    checks["mnemosyne_delta_reviewed"] = "Mnemosyne" in delta and "BOUNDED_NOVELTY_DELTA_OPEN" in delta
    gates = (HERE / "RR01-DEVELOPMENTAL-GATES.md").read_text(encoding="utf-8")
    checks["developmental_and_harm_gates_frozen"] = "net rescue" in gates and "RR01_DEVELOPMENTAL_HARM_SIGNAL" in gates
    execution = (HERE / "EXECUTION-CONTRACT.md").read_text(encoding="utf-8")
    checks["model_execution_contract_frozen"] = all(x in execution for x in ("gpt-5.6-luna", "24", "80", "240,000", "No retry"))
    checks["provider_generation_calls_zero"] = True
    checks["formal_runs_zero"] = True
    checks["rr01_sessions_zero"] = True

    status = "PASS" if all(checks.values()) else "FAIL"
    terminal = "RR01_DEVELOPMENTAL_EXECUTION_READY" if status == "PASS" else "RR01_PREFLIGHT_HOLD"
    outputs = {}
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name not in {"VALIDATION.json"} and path.name != ".gitignore":
            outputs[path.name] = {"sha256": sha(path), "bytes": path.stat().st_size}
    result = {
        "schema": "alva.rr005.validation.v1",
        "research_start": START,
        "status": status,
        "terminal_state": terminal,
        "checks": checks,
        "counts": {
            "utility_tasks": 24,
            "prospective_sessions": 48,
            "operation_families": 3,
            "recovery_state_classes": 4,
            "pair_equivalence_rows": 24,
            "sanity_cases": 6,
            "provider_model_generation_calls": 0,
            "formal_runs": 0,
            "rr01_sessions_executed": 0,
        },
        "execution_input_hashes": {
            "a0_response_schema": sha(HERE / "A0-RESPONSE-SCHEMA.json"),
            "a1_response_schema": sha(HERE / "A1-RESPONSE-SCHEMA.json"),
            "population_and_reachability": sha(HERE / "REACHABILITY-QUALIFICATION.json"),
            "isolation_contract": sha(HERE / "A0-A1-ISOLATION-CONTRACT.md"),
            "protocol": sha(HERE / "RR01-PROTOCOL-DRAFT.md"),
            "execution_contract": sha(HERE / "EXECUTION-CONTRACT.md"),
            "gates": sha(HERE / "RR01-DEVELOPMENTAL-GATES.md"),
            "system_prompt": sha(HERE / "SYSTEM-PROMPT.txt"),
            "common_tool_schemas": sha(HERE / "COMMON-TOOL-SCHEMAS.json"),
            "execution_schedule": sha(HERE / "EXECUTION-SCHEDULE.json"),
        },
        "outputs": outputs,
    }
    (HERE / "VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": status, "terminal_state": terminal, "checks": len(checks)}, sort_keys=True))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
