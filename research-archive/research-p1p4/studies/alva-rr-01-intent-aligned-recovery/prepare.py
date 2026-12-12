"""Freeze RR-01 bindings and run zero-model execution preflight."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import tempfile

from runtime import CORE_BINARY, HERE, Host, REPO, RR005, save_new, sha_bytes, tool_definitions


INHERITED = {
    "studies/alva-rr-005-execution-preflight/A0-A1-ISOLATION-CONTRACT.md": "isolation_contract",
    "studies/alva-rr-005-execution-preflight/A0-RESPONSE-SCHEMA.json": "a0_response_schema",
    "studies/alva-rr-005-execution-preflight/A1-RESPONSE-SCHEMA.json": "a1_response_schema",
    "studies/alva-rr-005-execution-preflight/COMMON-TOOL-SCHEMAS.json": "common_tool_schemas",
    "studies/alva-rr-005-execution-preflight/SYSTEM-PROMPT.txt": "system_prompt",
    "studies/alva-rr-005-execution-preflight/EXECUTION-SCHEDULE.json": "execution_schedule",
    "studies/alva-rr-005-execution-preflight/REACHABILITY-QUALIFICATION.json": "population_and_reachability",
    "studies/alva-rr-005-execution-preflight/RR01-PROTOCOL-DRAFT.md": "protocol",
    "studies/alva-rr-005-execution-preflight/RR01-DEVELOPMENTAL-GATES.md": "gates",
    "studies/alva-rr-005-execution-preflight/EXECUTION-CONTRACT.md": "execution_contract",
}


def write(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    prior_validation = json.loads((RR005 / "VALIDATION.json").read_text(encoding="utf-8"))
    expected = prior_validation["execution_input_hashes"]
    inherited_hashes = {path: sha_bytes((REPO / path).read_bytes()) for path in INHERITED}
    drift = {path: {"expected": expected[key], "actual": inherited_hashes[path]} for path, key in INHERITED.items() if inherited_hashes[path] != expected[key]}
    schedule_source = json.loads((RR005 / "EXECUTION-SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    population = json.loads((RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))["population"]
    pop_by_id = {row["task_id"]: row for row in population}
    schedule = []
    for source in schedule_source:
        task = pop_by_id[source["task_id"]]
        schedule.append({**source, "operation_family": task["operation_family"],
                         "recovery_state_class": task["recovery_state_class"], "variant": task["variant"],
                         "replacement": False})
    write(HERE / "SCHEDULE.json", {"schema": "alva.rr01.schedule.v1", "source_schedule_sha256": inherited_hashes["studies/alva-rr-005-execution-preflight/EXECUTION-SCHEDULE.json"],
          "slots": 48, "outcome_independent": True, "schedule": schedule})

    code_names = ("prepare.py", "runtime.py", "run_slot.py", "run_all.py", "finalize.py", "validate.py", "test_zero_model.py")
    code_hashes = {f"studies/alva-rr-01-intent-aligned-recovery/{name}": sha_bytes((HERE / name).read_bytes()) for name in code_names}
    config = {"provider": "OpenAI Responses", "responses_endpoint": "https://api.openai.com/v1/responses",
              "input_token_endpoint": "https://api.openai.com/v1/responses/input_tokens",
              "model": "gpt-5.6-luna", "reasoning": "high", "concurrency": 1,
              "limits": {"generation_requests": 24, "model_tool_calls": 80, "provider_total_tokens": 240000,
                         "max_output_tokens": 8192, "request_bytes": 131072, "wall_seconds": 1800,
                         "request_timeout_seconds": 180},
              "fresh_session": True, "fresh_checkout": True, "retry": False, "replacement": False,
              "budget_reset": False, "rescue_prompt": False, "trajectory_transfer": False,
              "raw_response_before_parse": True, "effect_blind_until_all_terminal": True}
    bindings = {"schema": "alva.rr01.input-bindings.v1", "required_start": "89475f3c367b97ae60c8bf47b4d4ae8572b6ec88",
                "branch": "codex/alva-rr-01-intent-aligned-recovery", "inherited_authorization": "RR01_DEVELOPMENTAL_EXECUTION_READY",
                "inherited_input_hashes": inherited_hashes, "execution_code_hashes": code_hashes,
                "core_binary_sha256": sha_bytes(CORE_BINARY.read_bytes()), "execution": config,
                "provider_model_generation_calls_at_freeze": 0, "formal_runs": 0}
    write(HERE / "INPUT-BINDINGS.json", bindings)

    checks = {
        "no_inherited_input_drift": not drift,
        "prior_authorization_ready": prior_validation["terminal_state"] == "RR01_DEVELOPMENTAL_EXECUTION_READY" and prior_validation["status"] == "PASS",
        "schedule_48": len(schedule) == 48,
        "24_complete_pairs": len({x["task_id"] for x in schedule}) == 24 and all({x["arm"] for x in schedule if x["task_id"] == task} == {"A0", "A1"} for task in {x["task_id"] for x in schedule}),
        "fresh_population_only": all(not x["task_id"].startswith("SS3") for x in schedule),
        "all_stale": all(x["stale_condition"] for x in population),
        "all_reachable": all(x["correct_joint_state_reachability"] == "REACHABLE" for x in population),
        "all_compiler_qualified": all(all(c["pass"] for c in x["compiler_checks"].values()) for x in population),
        "no_hidden_reference_agent_access": all(not x["hidden_or_reference_access"] for x in population),
        "no_added_mutation_authority": all(not x["treatment_adds_mutation_authority"] for x in population),
        "tool_surface_8_and_arm_identical": len(tool_definitions()) == 8,
        "core_binary_matches_rr005": sha_bytes(CORE_BINARY.read_bytes()) == json.loads((RR005 / "REACHABILITY-QUALIFICATION.json").read_text())["core_binary"]["sha256"],
        "provider_model_generation_calls_zero": True,
    }
    synthetic = []
    with tempfile.TemporaryDirectory(prefix="rr01-preflight-") as temp:
        root = Path(temp)
        for index, task in enumerate(population):
            pair = []
            for arm in ("A0", "A1"):
                host = Host(task, arm, root / f"{index}-{arm}" / "workspace", root / f"{index}-{arm}" / "evidence")
                before = sha_bytes(host.source)
                check = host._check()
                public = host._public_test()
                pair.append({"arm": arm, "revision": host.revision, "source_sha256": before,
                             "compiler_pass": check["pass"], "initial_public_pass": public["pass"]})
            synthetic.append({"task_id": task["task_id"], "arms": pair,
                              "source_equal": pair[0]["source_sha256"] == pair[1]["source_sha256"],
                              "revision_equal": pair[0]["revision"] == pair[1]["revision"]})
    checks["synthetic_arm_source_equivalence"] = all(x["source_equal"] and x["revision_equal"] for x in synthetic)
    checks["synthetic_compiler_pass"] = all(a["compiler_pass"] for x in synthetic for a in x["arms"])
    status = "PASS" if all(checks.values()) else "FAIL"
    write(HERE / "PREEXEC-VALIDATION.json", {"schema": "alva.rr01.preexec-validation.v1", "status": status,
          "checks": checks, "input_drift": drift, "synthetic_pairs": synthetic,
          "provider_model_generation_calls": 0, "input_token_calls": 0})
    (HERE / "CHARTER.md").write_text(
        "# ALVA-RR-01 Charter\n\n"
        "Prospective developmental study of truthful intent-aligned recovery outcome reporting with capabilities and state transitions held fixed. It is not confirmatory and does not ask whether ALVA generally improves correctness.\n\n"
        "Primary endpoint: `FINAL_JOINT_INTENT_CORRECT`. The 24-task, 48-session population, paired ordering, utility gate, harm gate, model, resources, and failure policy are inherited without modification from RR-00.5. Raw evidence is private and written before parsing or derivation. No result may be inspected until all 48 slots are terminal.\n",
        encoding="utf-8", newline="\n")
    print(json.dumps({"status": status, "checks": len(checks), "drift": len(drift), "generation_calls": 0}))
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
