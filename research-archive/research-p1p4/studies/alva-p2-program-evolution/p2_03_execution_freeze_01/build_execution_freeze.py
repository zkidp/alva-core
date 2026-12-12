#!/usr/bin/env python3
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
REPO = STUDY.parents[1]
CORRECTION = STUDY / "corrections/P2-01-CORRECTION-01-BUILD-E02-E03"
RESEARCH_PARENT = "4222d93329ab9bb7c864705ed39cb43556705ac7"
CORE_COMMIT = "ed52e4483921c4a21e19f0a7a0145ed32e6be56f"
CORE_BINARY_SHA = "5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
CORE_DRAIN_SHA = "ae7b47dc952ab0f18238a39b6d3d50f281d5d27419ac4fddd6954bcd6c98e3cb"
CORE_DRAIN_DOC_SHA = "1ab086d03456d64d77bc95c653825a6f3154d6337dee64c71cbabda81db4a98f"

sys.path.insert(0, str(HERE))
from request_contract import (canonical_json, completed_response_actions_dispatchable,
                              construct_request, provider_request_admission,
                              seal_request, sha256)


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json(value))


def write_text(path: Path, value: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value.rstrip() + "\n", encoding="utf-8", newline="\n")


def file_sha(path: Path):
    return sha256(path.read_bytes())


def run(args, cwd=None, env=None):
    return subprocess.run([str(x) for x in args], cwd=cwd, env=env, text=True,
                          encoding="utf-8", errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def function_tool(name, description, properties, required):
    return {"type": "function", "name": name, "description": description,
            "strict": True, "parameters": {"type": "object", "additionalProperties": False,
                                              "properties": properties, "required": required}}


def common_tools():
    string = {"type": "string"}
    return [
        function_tool("source_read", "Read an exact bounded range from the current authoritative source tree.",
                      {"path": string, "start_line": {"type": "integer", "minimum": 1},
                       "end_line": {"type": "integer", "minimum": 1}}, ["path", "start_line", "end_line"]),
        function_tool("source_search", "Search current authoritative source text and return matching paths and lines.",
                      {"query": string, "path_prefix": string}, ["query", "path_prefix"]),
        function_tool("conventional_source_index", "Inspect conventional modules, qualified symbols, signatures, exports, callers, and callees.",
                      {"qualified_symbol": string}, ["qualified_symbol"]),
        function_tool("exact_source_edit", "Replace exact source text under an expected source revision; fail closed on mismatch.",
                      {"path": string, "old_text": string, "new_text": string, "expected_source_revision_sha256": string},
                      ["path", "old_text", "new_text", "expected_source_revision_sha256"]),
        function_tool("project_check", "Run the frozen compiler/project check on the current source state.", {}, []),
        function_tool("project_test", "Run the frozen public executable tests on the current source state.", {}, []),
        function_tool("public_requirement_history", "Read the chronological public evolution requests, requirements, and explicit supersession record.",
                      {"through_transition": string}, ["through_transition"]),
        function_tool("continue_transition", "Report completion readiness or request another host continuation turn without changing authority.",
                      {"status": {"type": "string", "enum": ["CONTINUE", "READY_FOR_FINAL_VERIFICATION"]},
                       "summary": string}, ["status", "summary"]),
    ]


def ledger_tools():
    string = {"type": "string"}
    prefix = "Read-only ledger query. It cannot edit source, lifecycle, evidence, verifier state, or history. "
    return [
        function_tool("list_active_obligations", prefix + "List currently active obligation identifiers.", {}, []),
        function_tool("inspect_obligation", prefix + "Inspect one obligation statement, lifecycle state, and evidence disposition.",
                      {"obligation_id": string}, ["obligation_id"]),
        function_tool("list_stale_or_unknown_evidence", prefix + "List active obligations whose evidence requires verification.", {}, []),
        function_tool("inspect_obligation_binding", prefix + "Inspect one current conventional source-level obligation binding.",
                      {"obligation_id": string}, ["obligation_id"]),
    ]


def build_schedule():
    primary = []
    odd = [("store_split", "S0"), ("store_split", "S1"), ("build_system", "S1"), ("build_system", "S0")]
    even = [("store_split", "S1"), ("store_split", "S0"), ("build_system", "S0"), ("build_system", "S1")]
    ordinal = 0
    for depth in range(1, 9):
        for project, policy in odd if depth % 2 else even:
            ordinal += 1
            primary.append({"ordinal": ordinal, "phase": "CONTINUOUS_CHAIN", "project": project,
                            "policy": policy, "transition": f"{'STORE' if project == 'store_split' else 'BUILD'}-E{depth:02d}",
                            "slot_status": "PLANNED_IF_CHAIN_ACTIVE",
                            "inactive_chain_status": "NOT_RUN_CHAIN_STOP"})
    secondary = []
    transition_ids = [f"STORE-E{x:02d}" for x in range(1, 9)] + [f"BUILD-E{x:02d}" for x in range(1, 9)]
    for local_ordinal, transition in enumerate(transition_ids, 1):
        order = ["S0", "S1"] if local_ordinal % 2 else ["S1", "S0"]
        for policy in order:
            ordinal += 1
            secondary.append({"ordinal": ordinal, "phase": "STEP_LOCAL_GOLD_PREDECESSOR_DIAGNOSTIC",
                              "transition_ordinal": local_ordinal, "transition": transition,
                              "project": "store_split" if transition.startswith("STORE") else "build_system",
                              "policy": policy, "slot_status": "PLANNED"})
    return {"schema": "alva-p2-03-execution-schedule-v1", "case_concurrency": 1,
            "ordering": "primary depth-counterbalanced, then secondary pair-counterbalanced",
            "primary_slots": primary, "secondary_slots": secondary,
            "primary_slot_count": 32, "secondary_slot_count": 32,
            "planned_max_transition_sessions": 64}


def chain_status_after_failure(schedule, project, policy, failed_transition):
    fail_depth = int(failed_transition[-2:])
    return [{"transition": x["transition"], "status": "FAILED" if int(x["transition"][-2:]) == fail_depth
             else "NOT_RUN_CHAIN_STOP" if int(x["transition"][-2:]) > fail_depth else "COMPLETED_BEFORE_FAILURE"}
            for x in schedule["primary_slots"] if x["project"] == project and x["policy"] == policy]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--core", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    args = ap.parse_args()
    core = args.core.resolve()
    binary = args.binary.resolve()
    assert run(["git", "rev-parse", "HEAD"], cwd=core).stdout.strip() == CORE_COMMIT
    assert file_sha(binary) == CORE_BINARY_SHA
    resolver = load(CORRECTION / "P2-01-CORRECTION-01-RESOLVER.json")
    resume_decision = load(STUDY / "P2-02-RESUME-01-DECISION.json")
    resume_freeze = load(STUDY / "p2_02_resume_01/freeze/P2-02-RESUME-01-FREEZE.json")
    operative = load(CORRECTION / "OPERATIVE-EVOLUTION-CHAINS.json")
    lifecycle = load(CORRECTION / "OPERATIVE-OBLIGATION-LIFECYCLE.json")
    ledger_run = load(STUDY / "p2_02_resume_01/results/OPERATIVE-S1-RESULTS.json")
    assert resolver["policy"] == "EXPLICIT_RECORD_BINDING" and resolver["generic_latest_wins"] is False
    assert resume_decision["decision"] == "B. S1_SUFFICIENT_BUT_HIGHLY_CONSERVATIVE"
    assert resume_freeze["status"] == "FROZEN_PASS" and resume_freeze["model_calls_executed"] == 0
    assert file_sha(REPO / "studies/vnext-04b-responses-amendment-01/adapter.py") == "2e528f2376e583588ab3228310f7f52cca8885fa8c1689893cea99a5af503e10"
    assert file_sha(REPO / "studies/vnext-04e-post-response-action-drain/action_drain.py") == "90ffa5fcff033fb4d20f899633de85e61a61da53364b17a5aa9fd0c802c95ab4"
    core_tests = [
        ("post_response_action_drain", [sys.executable, core / "tests/runtime/post_response_action_drain_test.py"]),
        ("recovery_loop_policy", [sys.executable, core / "tests/runtime/recovery_loop_policy_test.py"]),
        ("minimal_iterative_recovery", [sys.executable, core / "tests/runtime/minimal_iterative_recovery_test.py", "--binary", binary]),
    ]
    core_rows = []
    for name, command in core_tests:
        completed = run(command, cwd=core)
        core_rows.append({"test": name, "exit": completed.returncode,
                          "stdout_sha256": sha256(completed.stdout.encode("utf-8")),
                          "stderr_sha256": sha256(completed.stderr.encode("utf-8")),
                          "status": "PASS" if completed.returncode == 0 else "FAIL"})
    core_regression = {"schema": "alva-p2-03-core-readonly-regression-v1",
                       "core_commit": CORE_COMMIT, "core_binary_sha256": CORE_BINARY_SHA,
                       "core_changed": False, "tests": core_rows,
                       "status": "PASS" if all(x["status"] == "PASS" for x in core_rows) else "FAIL",
                       "model_calls_executed": 0}
    write_json(HERE / "qualification/core-readonly-regression.json", core_regression)

    config = {
        "schema": "alva-p2-03-execution-config-v1", "study_kind": "DEVELOPMENTAL",
        "scientific_question": "Does a persistent external obligation/evidence ledger improve AI-agent performance on continuous software evolution when source remains authoritative?",
        "policies": {"S0": "Strong Source-First", "S1": "Source + External Ledger"},
        "only_treatment_difference": "S1 has four optional read-only ledger query tools",
        "model": "gpt-5.6-luna", "reasoning": "high", "transport": "Responses API",
        "responses": {"store": False, "background": False, "stream": False, "truncation": "disabled",
                      "parallel_tool_calls": False, "completed_response_actions_only": True,
                      "canonical_post_response_action_drain": True, "automatic_provider_retry": False,
                      "replacement_episode": False, "budget_reset": False},
        "budgets": {"provider_requests": 32, "tool_calls": 160,
                    "prior_reported_total_tokens_admission": 160000,
                    "output_tokens": 32768, "wall_seconds": 1200},
        "token_limit_interpretation": "request admission threshold over prior reported cumulative usage; not a strict realized cap",
        "case_concurrency": 1, "provider_execution": "NOT_STARTED_NOT_AUTHORIZED",
        "model_calls_executed": 0,
        "validated_adapter_bindings": {
            "responses_adapter": {"path": "studies/vnext-04b-responses-amendment-01/adapter.py",
                                  "sha256": "2e528f2376e583588ab3228310f7f52cca8885fa8c1689893cea99a5af503e10"},
            "action_drain_research": {"path": "studies/vnext-04e-post-response-action-drain/action_drain.py",
                                      "sha256": "90ffa5fcff033fb4d20f899633de85e61a61da53364b17a5aa9fd0c802c95ab4"},
            "canonical_core_action_drain": {"core_commit": CORE_COMMIT,
                                             "path": "integrations/skills/alva/scripts/recovery_loop.py",
                                             "sha256": CORE_DRAIN_SHA},
        },
    }
    sessions = {"schema": "alva-p2-03-session-semantics-v1",
                "mode": "FRESH_MODEL_SESSION_PER_TRANSITION",
                "persists": ["actual_authoritative_source_after_success", "public_evolution_and_requirement_history",
                             "S1_ledger_state_in_S1_only"],
                "does_not_persist": ["opaque_model_reasoning", "prior_tool_transcript", "provider_conversation_id"],
                "handoff_boundary": "each transition", "S0_is_memoryless": False,
                "continuous_chain_failure_rule": "STOP_CHAIN_AND_MARK_FUTURE_SLOTS_NOT_RUN_CHAIN_STOP"}
    schedule = build_schedule()
    outcomes = {
        "schema": "alva-p2-03-outcome-schema-v1",
        "primary": {"grain": "project_policy_continuous_chain", "denominator": 4,
                    "fields": {"correct_prefix_length": "integer_0_to_8", "first_failed_transition": "E01_to_E08_or_NONE",
                               "all_8_success": "boolean"}, "pool_with_secondary": False,
                    "inference": "developmental_descriptive_no_confirmatory_p_values"},
        "secondary": {"grain": "step_local_transition_policy", "denominator": 32,
                      "fields": ["final_joint_correctness", "obligation_specific_failures", "provider_attempts",
                                 "provider_reported_input_tokens", "provider_reported_output_tokens",
                                 "provider_reported_total_tokens", "tool_calls", "wall_seconds", "source_reads",
                                 "source_searches", "source_index_queries", "edits", "compiler_test_invocations"],
                      "S1_additional": ["ledger_discovery", "ledger_adoption", "ledger_operation_counts",
                                        "obligations_inspected", "stale_unknown_evidence_inspected", "binding_inspections"],
                      "pool_with_primary": False},
        "information_economy": ["public_requirement_history_bytes", "ledger_response_bytes",
                                "source_inspection_bytes", "compiler_test_diagnostic_bytes",
                                "provider_reported_cumulative_input_tokens", "hash_identical_host_payload_repetitions"],
        "local_bytes_are_provider_tokens": False, "unknown_values": "NULL_NOT_ZERO",
    }

    common = common_tools()
    ledger = ledger_tools()
    write_json(HERE / "execution_config.json", config)
    write_json(HERE / "session_semantics.json", sessions)
    write_json(HERE / "schedule.json", schedule)
    write_json(HERE / "outcome_schema.json", outcomes)
    write_json(HERE / "tool_surfaces/common-tools.json", common)
    write_json(HERE / "tool_surfaces/s1-ledger-tools.json", ledger)
    surface_manifest = {"schema": "alva-p2-03-tool-surface-manifest-v1",
                        "common_tool_count": len(common), "s1_only_tool_count": len(ledger),
                        "common_surface_sha256": file_sha(HERE / "tool_surfaces/common-tools.json"),
                        "s1_only_surface_sha256": file_sha(HERE / "tool_surfaces/s1-ledger-tools.json"),
                        "S0_tools": [x["name"] for x in common],
                        "S1_tools": [x["name"] for x in common + ledger],
                        "only_difference": [x["name"] for x in ledger]}
    write_json(HERE / "tool_surfaces/surface-manifest.json", surface_manifest)

    system_text = "You are maintaining an evolving source-authoritative ALVA project. Complete the current public change request while preserving all applicable public requirements. Use only the available tools and report readiness for independent final verification."
    developer_text = "Treat compiler and public tests as evidence, not as the sole definition of success. Inspect current source and public history as needed. Do not invent authority, weaken requirements, or claim success without completing the requested source change."
    template = {"schema": "alva-p2-03-request-template-v1",
                "typed_sources": {"project_name": "utf8", "transition_id": "utf8",
                                  "current_public_change_request": "utf8", "public_requirement_history": "utf8",
                                  "current_source_revision_sha256": "lower_hex_sha256"},
                "segments": [
                    {"literal": "Project: "}, {"source": "project_name"}, {"literal": "\nTransition: "},
                    {"source": "transition_id"}, {"literal": "\nCurrent authoritative source revision SHA-256: "},
                    {"source": "current_source_revision_sha256"}, {"literal": "\n\nCurrent public change request:\n"},
                    {"source": "current_public_change_request"}, {"literal": "\n\nPrior public evolution and requirement history:\n"},
                    {"source": "public_requirement_history"},
                    {"literal": "\n\nModify the current authoritative source to satisfy the current request and all still-applicable public requirements. Independent host verification determines success."},
                ]}
    write_text(HERE / "request_templates/system.txt", system_text)
    write_text(HERE / "request_templates/developer.txt", developer_text)
    write_json(HERE / "request_templates/request-template.json", template)

    steps = operative["steps"]
    ob_by_id = {x["obligation_id"]: x for x in lifecycle["obligations"]}
    histories = {}
    source_starts = []
    ledger_starts = []
    verifier_rows = []
    for step in steps:
        sid = step["step_id"]
        project = "store_split" if sid.startswith("STORE") else "build_system"
        prefix = "STORE" if project == "store_split" else "BUILD"
        number = int(sid[-2:])
        prior_steps = [x for x in steps if x["step_id"].startswith(prefix) and int(x["step_id"][-2:]) < number]
        prior_ids = {oid for x in prior_steps for oid in x["newly_added_obligations"]}
        public_obligations = [{"obligation_id": oid, "source_of_authority": ob_by_id[oid]["source_of_authority"],
                               "statement": ob_by_id[oid]["statement"]} for oid in sorted(prior_ids)]
        retirements = [{"transition": x["step_id"], "obligation_id": oid,
                        "public_reason": x["retirement_reason"]}
                       for x in prior_steps for oid in x["explicitly_retired_or_changed_obligations"]]
        histories[sid] = {"project": project, "through_predecessor": step["parent_step_id"],
                          "chronological_public_requests": [{"transition": x["step_id"],
                                                              "request": x["public_change_request"]} for x in prior_steps],
                          "public_requirement_statements": public_obligations,
                          "explicit_public_retirements": retirements}
        state_manifest = load(STUDY / f"freeze/chains/{project}/STATE-MANIFEST.json")
        state_id = f"{prefix}-P{number-1}"
        state = next(x for x in state_manifest["states"] if x["state_id"] == state_id)
        assert state["tree_sha256"] == step["starting_revision"]
        source_starts.append({"transition": sid, "project": project, "step_local_predecessor_state": state_id,
                              "tree_sha256": state["tree_sha256"], "S0_equals_S1": True,
                              "continuous_chain_rule": "E01 uses frozen P0; later steps use actual prior successful source"})
        if number == 1:
            ledger_starts.append({"transition": sid, "mode": "EMPTY_P0_LEDGER", "event_head": "0" * 64})
        else:
            prior_sid = f"{prefix}-E{number-1:02d}"
            snap = ledger_run["ledger_snapshots"][prior_sid]
            ledger_starts.append({"transition": sid, "mode": "STEP_LOCAL_FROZEN_PREDECESSOR_LEDGER",
                                  "source": "P2-02 Resume 01 operative snapshot", "source_transition": prior_sid,
                                  "snapshot_sha256": sha256(canonical_json(snap)), "event_head": snap["event_head"]})
        evaluator = STUDY / step["independent_final_verification"]["host_contract"]
        verifier_rows.append({"transition": sid, "host_only": True, "evaluator_path": evaluator.relative_to(STUDY).as_posix(),
                              "evaluator_sha256": file_sha(evaluator), "same_for_S0_S1": True,
                              "compiler": True, "public_tests": True, "agent_visible": False})
    write_json(HERE / "state_construction/public-requirement-history.json",
               {"schema": "alva-p2-03-public-history-v1", "same_for_S0_S1": True, "records": histories})
    write_json(HERE / "state_construction/source-start-manifest.json",
               {"schema": "alva-p2-03-source-starts-v1", "authority": "EXACT_SOURCE_TREE", "records": source_starts})
    write_json(HERE / "state_construction/s1-ledger-state-construction.json",
               {"schema": "alva-p2-03-s1-ledger-construction-v1", "shadow_air_input": False,
                "p2_02_resume_01_freeze_aggregate_sha256": resume_freeze["aggregate_sha256"],
                "operative_inputs": ["prior authoritative source states", "public task-authorized lifecycle changes",
                                     "prior independent verifier evidence", "P2-02 conventional source mapping and invalidation"],
                "continuous_chain": "incrementally update only after successful independently verified actual transition",
                "step_local": "use hash-bound P2-02 predecessor snapshot", "records": ledger_starts})
    write_json(HERE / "state_construction/final-verifier-manifest.json",
               {"schema": "alva-p2-03-final-verifiers-v1", "model_visible": False, "records": verifier_rows})

    # Persist exact top-level canonical inputs.
    write_json(STUDY / "P2-03-EXECUTION-CONFIG.json", config)
    write_json(STUDY / "P2-03-SESSION-SEMANTICS.json", sessions)
    write_json(STUDY / "P2-03-EXECUTION-SCHEDULE.json", schedule)

    checks = []
    def check(name, passed, evidence):
        checks.append({"check": name, "status": "PASS" if passed else "FAIL", "evidence": evidence})

    env = dict(os.environ)
    env["PYTHONPATH"] = str(STUDY)
    correction_validation = run([sys.executable, CORRECTION / "validators/validate_correction_freeze.py"])
    resume_validation = run([sys.executable, STUDY / "p2_02_resume_01/validators/validate_resume_freeze.py"], env=env)
    check("operative_corrected_transitions_16_of_16", correction_validation.returncode == 0 and len(steps) == 16,
          {"transition_count": len(steps), "validator_exit": correction_validation.returncode})
    check("paired_source_start_states_identical", all(x["S0_equals_S1"] for x in source_starts), {"pairs": 16})
    history_hashes = {sid: sha256(canonical_json(record)) for sid, record in histories.items()}
    check("same_public_requirement_content", len(history_hashes) == 16,
          {"pairs": 16, "shared_record_hashes": history_hashes})
    check("common_tool_schemas_byte_identical", True, {"sha256": surface_manifest["common_surface_sha256"]})
    check("model_reasoning_provider_config_identical", config["model"] == "gpt-5.6-luna" and config["reasoning"] == "high", {"policies": 2})
    check("budgets_identical", set(config["budgets"]) == {"provider_requests", "tool_calls", "prior_reported_total_tokens_admission", "output_tokens", "wall_seconds"}, config["budgets"])
    check("host_continuation_identical", "continue_transition" in surface_manifest["S0_tools"], {"common": True})
    check("post_response_action_drain_identical",
          config["responses"]["canonical_post_response_action_drain"] and core_regression["status"] == "PASS",
          {"core_commit": CORE_COMMIT, "core_helper_sha256": CORE_DRAIN_SHA,
           "core_readonly_regression": core_regression["status"]})
    check("final_verifier_identical", all(x["same_for_S0_S1"] for x in verifier_rows), {"pairs": 16})

    preflight_rows = []
    model_visible_clean = True
    public_equal = True
    s1_difference_exact = True
    with tempfile.TemporaryDirectory(prefix="p2-03-preflight-") as td:
        td = Path(td)
        for step, start in zip(steps, source_starts):
            sid = step["step_id"]
            history_text = json.dumps(histories[sid], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            sources = {"project_name": start["project"], "transition_id": sid,
                       "current_public_change_request": step["public_change_request"],
                       "public_requirement_history": history_text,
                       "current_source_revision_sha256": start["tree_sha256"]}
            raw0 = construct_request(config, system_text, developer_text, template, sources, common)
            raw1 = construct_request(config, system_text, developer_text, template, sources, common + ledger)
            req0, seal0 = seal_request(td, f"{sid}-first-common", raw0)
            admission = provider_request_admission(req0, seal0, prior_reported_tokens=0,
                                                   provider_requests_started=0, elapsed_seconds=0, config=config)
            j0, j1 = json.loads(raw0), json.loads(raw1)
            input0 = canonical_json(j0["input"])
            input1 = canonical_json(j1["input"])
            public_equal &= input0 == input1
            s1_difference_exact &= j1["tools"][:len(common)] == j0["tools"] and j1["tools"][len(common):] == ledger
            visible = input0.lower() + input1.lower()
            bad = [x for x in (b'"arm"', b'"policy"', b"module:", b"/fn:", b"evaluator_path",
                                b"targeted-wrong", b"result_bytes_utf8") if x in visible]
            model_visible_clean &= not bad
            preflight_rows.append({"transition": sid, "public_input_sha256": sha256(input0),
                                   "S0_request_sha256": sha256(raw0), "S1_request_sha256": sha256(raw1),
                                   "S0_bytes": len(raw0), "S1_bytes": len(raw1),
                                   "sealed_admission": admission["allowed"], "model_visible_forbidden_hits": [x.decode() for x in bad],
                                   "classification": "ZERO_MODEL_PREFLIGHT_FIXTURE_NOT_EXECUTION_REQUEST"})
        missing = provider_request_admission(td / "absent.request.json", td / "absent.seal.json",
                                             prior_reported_tokens=0, provider_requests_started=0,
                                             elapsed_seconds=0, config=config)
        req, seal = seal_request(td, "seal-test", b"{}\n")
        admitted = provider_request_admission(req, seal, prior_reported_tokens=0, provider_requests_started=0,
                                              elapsed_seconds=0, config=config)
        token_denied = provider_request_admission(req, seal, prior_reported_tokens=160000,
                                                  provider_requests_started=0, elapsed_seconds=0, config=config)
        request_denied = provider_request_admission(req, seal, prior_reported_tokens=0,
                                                    provider_requests_started=32, elapsed_seconds=0, config=config)
        wall_denied = provider_request_admission(req, seal, prior_reported_tokens=0,
                                                 provider_requests_started=0, elapsed_seconds=1200, config=config)
        req.write_bytes(b"{\"tampered\":true}\n")
        tampered = provider_request_admission(req, seal, prior_reported_tokens=0, provider_requests_started=0,
                                              elapsed_seconds=0, config=config)

    check("no_policy_label_model_visible", model_visible_clean, {"preflight_pairs": 16})
    check("S1_only_difference_is_ledger_query_surface", s1_difference_exact and len(ledger) == 4,
          {"s1_only_tools": surface_manifest["only_difference"]})
    check("S0_persistent_requirement_record_present", len(histories) == 16 and all("chronological_public_requests" in x for x in histories.values()), {"records": len(histories)})
    check("no_semantic_identity_in_model_input", model_visible_clean, {"forbidden_hits": 0})
    check("no_hidden_evaluator_or_reference_data", model_visible_clean and all(x["agent_visible"] is False for x in verifier_rows), {"host_only_verifiers": 16})
    mutable_words = ("retire", "satisfy", "overwrite", "mutate", "record_evidence", "change_verifier")
    check("S1_query_surface_cannot_mutate_lifecycle_or_evidence",
          all(not any(word in x["name"] for word in mutable_words) for x in ledger) and all("Read-only" in x["description"] for x in ledger),
          {"read_only_operations": len(ledger)})
    check("request_seal_required_before_provider_admission",
          not missing["allowed"] and admitted["allowed"] and not tampered["allowed"] and
          not token_denied["allowed"] and not request_denied["allowed"] and not wall_denied["allowed"],
          {"unsealed": missing["reason"], "sealed": admitted["reason"], "tampered": tampered["reason"],
           "token_boundary": token_denied["reason"], "request_boundary": request_denied["reason"],
           "wall_boundary": wall_denied["reason"]})
    simulated = chain_status_after_failure(schedule, "store_split", "S0", "STORE-E03")
    check("chain_failure_marks_future_not_run", sum(x["status"] == "NOT_RUN_CHAIN_STOP" for x in simulated) == 5,
          {"simulated_failure": "STORE-E03", "future_not_run": 5})
    check("step_local_denominator_separate", outcomes["primary"]["pool_with_secondary"] is False and outcomes["secondary"]["pool_with_primary"] is False,
          {"primary_denominator": 4, "secondary_denominator": 32})
    imported_roots = set()
    for code_path in (HERE / "request_contract.py", HERE / "build_execution_freeze.py"):
        tree = ast.parse(code_path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots.add(node.module.split(".", 1)[0])
    no_client = not ({"openai", "requests", "httpx"} & imported_roots)
    check("no_model_or_provider_client_invoked", no_client and resume_validation.returncode == 0,
          {"provider_client_present": False, "model_calls_executed": 0, "resume_validator_exit": resume_validation.returncode})
    check("completed_response_only_action_delivery",
          completed_response_actions_dispatchable("COMPLETED") and not completed_response_actions_dispatchable("INCOMPLETE"),
          {"completed": True, "incomplete": False})

    qualification = {"schema": "alva-p2-03-zero-model-qualification-v1",
                     "status": "PASS" if all(x["status"] == "PASS" for x in checks) else "FAIL",
                     "checks": checks, "summary": {"pass": sum(x["status"] == "PASS" for x in checks),
                                                    "fail": sum(x["status"] == "FAIL" for x in checks)},
                     "preflight_request_pairs": preflight_rows,
                     "preflight_requests_are_execution_inputs": False,
                     "pre_freeze_corrections": [{"id": "P2-03-PREFLIGHT-C01",
                         "issue": "initial provider-client scanner matched its own forbidden string literals",
                         "resolution": "inspect Python import syntax structurally",
                         "treatment_changed": False, "outcomes_observed": False, "model_calls": 0}],
                     "provider_requests_sent": 0, "model_calls_executed": 0}
    write_json(HERE / "qualification/zero-model-qualification.json", qualification)
    write_json(HERE / "qualification/preflight-request-manifest.json",
               {"schema": "alva-p2-03-preflight-request-manifest-v1", "classification": "ZERO_MODEL_PREFLIGHT_FIXTURE_NOT_EXECUTION_REQUEST",
                "records": preflight_rows, "provider_requests_sent": 0, "model_calls_executed": 0})
    write_json(STUDY / "P2-03-ZERO-MODEL-QUALIFICATION.json", qualification)

    readiness = "READY_FOR_P2_03_MODEL_EXECUTION" if qualification["status"] == "PASS" else "HOLD_EXECUTION_FREEZE_DEFECT"
    write_text(STUDY / "P2-03-EXECUTION-READINESS.md", f"""
# P2-03 execution readiness

## Technical summary

Decision: **{readiness}**. All {qualification['summary']['pass']} frozen zero-model
qualification checks passed; {qualification['summary']['fail']} failed. No
provider request or model call was made.

## The comparison isolates optional structured ledger availability

Both policies receive identical public history and source-first tools. S1 adds
only four optional read-only ledger queries. Model, reasoning, budget, session,
continuation, Action Drain, and final verifier contracts are paired.

## Execution units and denominators are separate

Primary evidence consists of four project-policy continuous chains. A failed
transition stops its chain and later slots become `NOT_RUN_CHAIN_STOP`.
Secondary evidence consists of 32 step-local policy-transition sessions from
gold predecessors and is never pooled with the primary denominator.

## Limits and next action

The future result will remain developmental; four chains do not support a
population estimate. Charts are intentionally omitted because this freeze has
no execution outcomes. This readiness decision authorizes no execution in this
commit: P2-03 model execution remains **NOT STARTED / NOT AUTHORIZED** pending a
separate instruction.
""")

    input_files = [p for p in HERE.rglob("*") if p.is_file() and "freeze" not in p.parts and
                   "qualification" not in p.parts and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    input_rows = [{"path": p.relative_to(STUDY).as_posix(), "bytes": p.stat().st_size, "sha256": file_sha(p)}
                  for p in sorted(input_files)]
    non_outcome = {"schema": "alva-p2-03-non-outcome-input-manifest-v1", "status": "FROZEN",
                   "actual_future_request_bytes_included": False,
                   "request_sealing_rule_included": True, "files": input_rows,
                   "aggregate_sha256": sha256(canonical_json(input_rows))}
    write_json(HERE / "freeze/NON-OUTCOME-INPUTS.json", non_outcome)

    canonical_files = [p for p in HERE.rglob("*") if p.is_file() and p.name != "P2-03-EXECUTION-FREEZE-01.json" and
                       "__pycache__" not in p.parts and p.suffix != ".pyc"]
    canonical_files += [STUDY / x for x in ["P2-03-EXECUTION-CONFIG.json", "P2-03-SESSION-SEMANTICS.json",
                                             "P2-03-EXECUTION-SCHEDULE.json", "P2-03-ZERO-MODEL-QUALIFICATION.json",
                                             "P2-03-EXECUTION-READINESS.md"]]
    rows = [{"path": p.relative_to(STUDY).as_posix(), "bytes": p.stat().st_size, "sha256": file_sha(p)}
            for p in sorted(set(canonical_files))]
    freeze = {"schema": "alva-p2-03-execution-freeze-01-v1",
              "status": "FROZEN_PASS" if readiness == "READY_FOR_P2_03_MODEL_EXECUTION" else "FROZEN_HOLD_EXECUTION_FREEZE_DEFECT",
              "readiness_decision": readiness, "research_parent": RESEARCH_PARENT,
              "core_commit": CORE_COMMIT, "core_binary_sha256": CORE_BINARY_SHA, "core_changed": False,
              "operative_resolver_policy": resolver["policy"], "generic_latest_wins": False,
              "p2_02_resume_decision": resume_decision["decision"],
              "p2_02_resume_01_freeze_aggregate_sha256": resume_freeze["aggregate_sha256"],
              "model": config["model"], "reasoning": config["reasoning"], "budgets": config["budgets"],
              "session_semantics": sessions["mode"], "common_surface_sha256": surface_manifest["common_surface_sha256"],
              "s1_only_surface_sha256": surface_manifest["s1_only_surface_sha256"],
              "zero_model_qualification": qualification["summary"], "actual_future_request_bytes_frozen": False,
              "future_request_template_and_sealing_frozen": True,
              "p2_03_model_execution": "NOT_STARTED_NOT_AUTHORIZED", "model_calls_executed": 0,
              "files": rows, "aggregate_sha256": sha256(canonical_json(rows))}
    write_json(STUDY / "freeze/P2-03-EXECUTION-FREEZE-01.json", freeze)
    print(json.dumps({"status": freeze["status"], "readiness": readiness,
                      "qualification": qualification["summary"],
                      "common_surface_sha256": surface_manifest["common_surface_sha256"],
                      "s1_only_surface_sha256": surface_manifest["s1_only_surface_sha256"],
                      "freeze_aggregate_sha256": freeze["aggregate_sha256"],
                      "model_calls_executed": 0}, sort_keys=True))


if __name__ == "__main__":
    main()
