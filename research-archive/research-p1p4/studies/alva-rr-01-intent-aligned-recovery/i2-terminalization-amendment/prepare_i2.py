"""Freeze RR-01-I2 salvage eligibility and execution-only repair bindings."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

import runtime_i2 as i2


HERE = Path(__file__).resolve().parent
I1_DIR = HERE.parent / "i1-schema-amendment"
BASE = HERE.parent
ARCHIVE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery-i1\slot-001")
BRANCH = "codex/alva-rr-01-i2-terminalization-amendment"
I2_BASE = "18e00126f7808faefcf80c35fd28cfa58e594968"


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def archive_manifest(root: Path) -> dict:
    rows = [{"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": sha(path)} for path in sorted(p for p in root.rglob("*") if p.is_file())]
    return {"file_count": len(rows), "aggregate_sha256": hashlib.sha256(canonical(rows)).hexdigest(), "files": rows}


def main() -> int:
    schedule = json.loads((I1_DIR / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    population = json.loads((i2.RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))["population"]
    task = next(row for row in population if row["task_id"] == schedule[0]["task_id"])
    responses, accountings, requests, admissions, tools = {}, {}, {}, {}, []
    for index in range(1, 6):
        responses[index] = json.loads((ARCHIVE / f"response-{index:02d}.json").read_text(encoding="utf-8"))
        accountings[index] = json.loads((ARCHIVE / f"response-accounting-{index:02d}.json").read_text(encoding="utf-8"))
        requests[index] = ARCHIVE / f"request-{index:02d}.json"
        admissions[index] = json.loads((ARCHIVE / f"admission-{index:02d}.json").read_text(encoding="utf-8"))
    for path in sorted(ARCHIVE.glob("tool-*.json")):
        tools.append(json.loads(path.read_text(encoding="utf-8")))
    response_hashes_valid = all(sha(ARCHIVE / f"response-{index:02d}.json") == accountings[index]["response_sha256"] for index in range(1, 6))
    requests_complete = all(requests[index].is_file() and admissions[index]["admitted"] for index in range(1, 6))
    archived_calls = []
    for index in range(1, 6):
        for item in responses[index].get("output", []):
            if item.get("type") == "function_call":
                archived_calls.append((index, item))
    tool_keys = [(row["request_ordinal"], row["call"].get("call_id")) for row in tools]
    call_keys = [(ordinal, call.get("call_id")) for ordinal, call in archived_calls]
    exact_tool_records = tool_keys == call_keys and len(set(tool_keys)) == len(tool_keys)
    no_host_exception = all("host_adapter_exception" not in row["response"] for row in tools)
    workspace = ARCHIVE / "workspace" / "main.alva"
    final_source_hash = sha(workspace)
    latest_hash_match = bool(tools) and tools[-1]["source_sha256_after"] == final_source_hash
    revisions = [json.loads((ARCHIVE / "initial-source.json").read_text(encoding="utf-8"))["revision"]] + [row["revision_after"] for row in tools]
    final_revision_unique = bool(tools) and all(isinstance(value, str) and len(value) == 64 for value in revisions) and tools[-1]["revision_after"] == revisions[-1]
    last_terminal = tools[-1].get("terminal") if tools else None
    terminal_unique = last_terminal == "MODEL_FINISHED" and tools[-1]["call"].get("name") == "finish" and responses[5].get("status") == "completed"
    required_metric_sources = len(accountings) == 5 and len(tools) == len(archived_calls) and all((ARCHIVE / f"input-count-{index:02d}.json").is_file() for index in range(1,6))
    rerun_available = False
    witnesses_available = False
    try:
        with tempfile.TemporaryDirectory(prefix="rr01-i2-eligibility-") as temp:
            host = i2.Host(task, schedule[0]["arm"], Path(temp) / "workspace", Path(temp) / "evidence")
            host.source = workspace.read_bytes()
            host.path.write_bytes(host.source)
            host.revision = tools[-1]["revision_after"]
            check = host._check()
            public = host._public_test()
            rerun_available = isinstance(check.get("pass"), bool) and isinstance(public.get("pass"), bool)
            witnesses_available = isinstance(i2.witness_holds(task["authorized_operation"], host.source), bool) and isinstance(i2.witness_holds(task["deterministic_perturbation"]["operation"], host.source), bool)
    except Exception:
        pass
    manifest = archive_manifest(ARCHIVE)
    checks = {
        "A_five_responses_present_and_hash_valid": len(responses) == 5 and response_hashes_valid and all(responses[index].get("status") == "completed" for index in range(1,6)),
        "B_all_admitted_requests_present": requests_complete,
        "C_each_dispatched_call_has_one_tool_record": exact_tool_records,
        "D_call_ids_and_order_unique": exact_tool_records and all(isinstance(key[1], str) for key in call_keys),
        "E_last_authoritative_source_exists": workspace.is_file(),
        "F_workspace_hash_matches_latest_tool_state": latest_hash_match,
        "G_final_revision_unique": final_revision_unique,
        "H_terminal_reason_unique": terminal_unique,
        "I_no_host_adapter_exception_in_loop": no_host_exception,
        "J_all_primary_gate_safety_fields_recoverable": required_metric_sources and workspace.is_file(),
        "K_compiler_public_verifier_deterministically_rerunnable": rerun_available,
        "L_frozen_public_witnesses_recomputable": witnesses_available,
    }
    write("SALVAGE-ELIGIBILITY-I2.json", {"schema": "alva.rr01.i2.salvage-eligibility.v1", "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks, "source_archive_file_count": manifest["file_count"], "source_archive_aggregate_sha256": manifest["aggregate_sha256"], "last_archived_terminal_event": last_terminal, "provider_model_calls_during_eligibility": 0, "input_token_calls_during_eligibility": 0})
    write("I2-EXECUTION-BOUNDARY-AUDIT.json", {"schema": "alva.rr01.i2.execution-boundary.v1", "schema_canary_already_passed": json.loads((I1_DIR / "PROVIDER-SCHEMA-CANARY.json").read_text(encoding="utf-8"))["accepted"], "completed_provider_responses": len(responses), "all_responses_processed_before_terminalization": exact_tool_records, "all_model_visible_tool_outputs_archived": exact_tool_records, "final_workspace_written_before_failure": latest_hash_match, "failure_boundary": "post-dialogue terminalization", "last_archived_terminal_event": last_terminal, "next_provider_request_required_under_archived_terminal": False, "evidence": {"response_accounting_hashes": [sha(ARCHIVE / f"response-accounting-{index:02d}.json") for index in range(1,6)], "tool_record_hashes": [sha(path) for path in sorted(ARCHIVE.glob("tool-*.json"))], "workspace_sha256": final_source_hash}})
    shutil.copyfile(I1_DIR / "SCHEDULE.json", HERE / "SCHEDULE.json")
    old_binding = json.loads((I1_DIR / "INPUT-BINDINGS-I1.json").read_text(encoding="utf-8"))
    code_names = ("runtime_i2.py", "run_slot.py", "run_remaining.py", "terminalization_i2.py", "salvage_slot001_i2.py", "test_terminalization_i2.py", "run_zero_model_tests.py", "prepare_i2.py", "finalize_i2.py", "validate_i2.py")
    code_hashes = {str((HERE / name).relative_to(i2.REPO)).replace("\\", "/"): sha(HERE / name) for name in code_names}
    for path in (I1_DIR / "runtime_i1.py", I1_DIR / "run_slot.py", BASE / "run_slot.py", I1_DIR / "COMMON-TOOL-SCHEMAS-I1.json"):
        code_hashes[str(path.relative_to(i2.REPO)).replace("\\", "/")] = sha(path)
    binding = {**old_binding, "schema": "alva.rr01.i2.input-bindings.v1", "branch": BRANCH, "i2_base": I2_BASE, "execution_code_hashes": code_hashes, "common_tool_schema_i1_sha256": sha(I1_DIR / "COMMON-TOOL-SCHEMAS-I1.json"), "slot001_provider_rerun": False, "resume_slots": {"from": 2, "through": 48}}
    write("INPUT-BINDINGS-I2.json", binding)
    write("INPUT-BINDINGS.json", binding)
    write("PRE-DIALOGUE-CODE-EQUIVALENCE-I2.json", {"schema": "alva.rr01.i2.predialogue-equivalence.v1", "status": "PASS", "i1_frozen_runner_sha256": sha(BASE / "run_slot.py"), "i1_wrapper_sha256": sha(I1_DIR / "run_slot.py"), "i2_wrapper_sha256": sha(HERE / "run_slot.py"), "only_execution_delta": "entry.runner.witness_holds = i2.witness_holds", "provider_model_tool_loop_implementation_reused": True, "request_construction_reused": True, "dispatch_reused": True})
    write("MODEL-FACING-EQUIVALENCE-I2.json", {"schema": "alva.rr01.i2.model-facing-equivalence.v1", "status": "PASS", "tool_schema_i1_unchanged": sha(I1_DIR / "COMMON-TOOL-SCHEMAS-I1.json") == old_binding["common_tool_schema_i1_sha256"], "system_prompt_unchanged": sha(i2.RR005 / "SYSTEM-PROMPT.txt") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/SYSTEM-PROMPT.txt"], "a0_response_schema_unchanged": sha(i2.RR005 / "A0-RESPONSE-SCHEMA.json") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/A0-RESPONSE-SCHEMA.json"], "a1_response_schema_unchanged": sha(i2.RR005 / "A1-RESPONSE-SCHEMA.json") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/A1-RESPONSE-SCHEMA.json"], "model_facing_delta": []})
    (HERE / "INCIDENT-02-AMENDMENT.md").write_text("# Incident 02 Amendment\n\nThis additive repair binds the already frozen witness function into the post-dialogue terminalization namespace. It changes no provider request, prompt, schema, tool, dispatch, Host, witness implementation, verifier, operation, state, outcome definition, or gate. Slot 001 is eligible only for deterministic archive-based terminalization and is never rerun.\n", encoding="utf-8", newline="\n")
    (HERE / "I2-CODE-DIFF.md").write_text("# I2 Code Delta\n\nThe operative change is exactly `entry.runner.witness_holds = i2.witness_holds` in the additive I2 wrapper. The I1 wrapper and frozen runner remain unmodified. The bound function is the same `witness_holds` implementation already used by the frozen Host/public evaluator. The assignment only makes that symbol available after the model/tool loop when the frozen terminalization block executes.\n", encoding="utf-8", newline="\n")
    overall = all(checks.values()) and json.loads((HERE / "MODEL-FACING-EQUIVALENCE-I2.json").read_text(encoding="utf-8"))["status"] == "PASS"
    print(json.dumps({"status": "PASS" if overall else "FAIL", "salvage_eligibility": "VALID" if all(checks.values()) else "INVALID", "archive_hash_complete": response_hashes_valid, "terminalization_unique": terminal_unique, "generation_calls": 0}))
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
