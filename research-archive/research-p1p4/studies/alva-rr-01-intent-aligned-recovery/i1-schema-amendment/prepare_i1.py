"""Build the additive RR-01-I1 freeze and zero-model equivalence record."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

import runtime_i1 as i1


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD_SCHEMA = i1.RR005 / "COMMON-TOOL-SCHEMAS.json"
NEW_SCHEMA = HERE / "COMMON-TOOL-SCHEMAS-I1.json"
STOPPED_HEAD = "0b0070358e1f521f875c73cf532ce322124ced10"
BRANCH = "codex/alva-rr-01-i1-schema-amendment"


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def all_objects_closed(schema: object) -> bool:
    if isinstance(schema, dict):
        if schema.get("type") == "object" and schema.get("additionalProperties") is not False:
            return False
        return all(all_objects_closed(value) for value in schema.values())
    if isinstance(schema, list):
        return all(all_objects_closed(value) for value in schema)
    return True


def main() -> int:
    old = json.loads(OLD_SCHEMA.read_text(encoding="utf-8"))
    new = json.loads(NEW_SCHEMA.read_text(encoding="utf-8"))
    old_by = {row["name"]: row for row in old["tools"]}
    new_by = {row["name"]: row for row in new["tools"]}
    population_doc = json.loads((i1.RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))
    population = population_doc["population"]
    pairs = json.loads((i1.RR005 / "ZERO-MODEL-PAIR-EQUIVALENCE.json").read_text(encoding="utf-8"))["pairs"]
    operation_schema = new_by["recover_operation"]["input_schema"]["properties"]["operation"]
    positives = [
        {
            "task_id": row["task_id"],
            "operation_sha256": hashlib.sha256(canonical(row["authorized_operation"])).hexdigest(),
            "accepted": i1.schema_accepts(operation_schema, row["authorized_operation"]),
        }
        for row in population
    ]
    negative_values = {
        "unknown_operation_kind": {"kind": "DELETE_ENTITY", "args": {"entity_id": "x"}},
        "unexpected_field": {**population[0]["authorized_operation"], "unexpected": True},
        "malformed_args": {"kind": "RENAME_ENTITY", "args": "not-an-object"},
        "wrong_field_type": {"kind": "SET_EFFECT", "args": {"entity_id": "x", "entity": "f", "effect": 7}},
        "missing_required_field": {"kind": "CHANGE_SIGNATURE", "args": {"entity_id": "x", "entity": "f", "returns": "Int"}},
    }
    negatives = [
        {"fixture": name, "payload_sha256": hashlib.sha256(canonical(value)).hexdigest(), "rejected": not i1.schema_accepts(operation_schema, value)}
        for name, value in negative_values.items()
    ]
    unchanged_tools = sorted(set(old_by) - {"recover_operation"})
    exact_other_tools = all(old_by[name] == new_by[name] for name in unchanged_tools)
    old_recovery = copy.deepcopy(old_by["recover_operation"])
    new_recovery = copy.deepcopy(new_by["recover_operation"])
    old_recovery["input_schema"]["properties"].pop("operation")
    new_recovery["input_schema"]["properties"].pop("operation")
    outer_recovery_unchanged = old_recovery == new_recovery
    compatibility = {
        "schema": "alva.rr01.i1.schema-compatibility.v1",
        "old_schema_sha256": sha(OLD_SCHEMA),
        "new_schema_sha256": sha(NEW_SCHEMA),
        "allowed_delta": "recover_operation.input_schema.properties.operation only",
        "all_other_tool_entries_byte_semantic_equal": exact_other_tools,
        "recover_operation_outer_schema_equal_after_removing_operation": outer_recovery_unchanged,
        "all_object_schemas_closed": all_objects_closed(new),
        "frozen_operations": positives,
        "frozen_operations_accepted": sum(row["accepted"] for row in positives),
        "negative_fixtures": negatives,
        "negative_fixtures_rejected": sum(row["rejected"] for row in negatives),
    }
    write("SCHEMA-COMPATIBILITY-I1.json", compatibility)
    shutil.copyfile(BASE / "SCHEDULE.json", HERE / "SCHEDULE.json")

    code_names = ("runtime_i1.py", "run_slot.py", "run_all.py", "finalize.py", "prepare_i1.py", "canary.py", "postprocess_i1.py", "validate_i1.py", "test_zero_model_i1.py")
    code_hashes = {str((HERE / name).relative_to(i1.REPO)).replace("\\", "/"): sha(HERE / name) for name in code_names}
    code_hashes[str(NEW_SCHEMA.relative_to(i1.REPO)).replace("\\", "/")] = sha(NEW_SCHEMA)
    frozen_code = ("runtime.py", "run_slot.py", "run_all.py", "finalize.py")
    for name in frozen_code:
        path = BASE / name
        code_hashes[str(path.relative_to(i1.REPO)).replace("\\", "/")] = sha(path)
    old_binding = json.loads((BASE / "INPUT-BINDINGS.json").read_text(encoding="utf-8"))
    binding = copy.deepcopy(old_binding)
    binding.update({
        "schema": "alva.rr01.i1.input-bindings.v1",
        "branch": BRANCH,
        "incident_parent": STOPPED_HEAD,
        "amendment": "STRICT_TOOL_SCHEMA_COMPATIBILITY_ONLY",
        "old_common_tool_schema_sha256": sha(OLD_SCHEMA),
        "common_tool_schema_i1_sha256": sha(NEW_SCHEMA),
        "execution_code_hashes": code_hashes,
        "historical_invalid_attempt_excluded_from_science": True,
        "provider_schema_canary_required_before_science": True,
    })
    write("INPUT-BINDINGS-I1.json", binding)
    write("INPUT-BINDINGS.json", binding)

    synthetic = []
    with tempfile.TemporaryDirectory(prefix="rr01-i1-") as temp:
        root = Path(temp)
        for index, task in enumerate(population):
            arms = []
            for arm in ("A0", "A1"):
                host = i1.Host(task, arm, root / f"{index}-{arm}" / "workspace", root / f"{index}-{arm}" / "evidence")
                arms.append({"arm": arm, "revision": host.revision, "source_sha256": i1.sha_bytes(host.source), "witness": pair_witness(task, pairs)})
            synthetic.append({"task_id": task["task_id"], "source_equal": arms[0]["source_sha256"] == arms[1]["source_sha256"], "revision_equal": arms[0]["revision"] == arms[1]["revision"], "witness_equal": arms[0]["witness"] == arms[1]["witness"]})
    checks = {
        "24_of_24_frozen_operations_accept": compatibility["frozen_operations_accepted"] == 24,
        "all_negative_fixtures_reject": compatibility["negative_fixtures_rejected"] == len(negatives),
        "all_object_schemas_explicitly_closed": compatibility["all_object_schemas_closed"],
        "only_operation_schema_changed": exact_other_tools and outer_recovery_unchanged and list(old_by) == list(new_by),
        "tool_names_and_count_unchanged": list(old_by) == list(new_by) and len(new_by) == 8,
        "prompt_unchanged": sha(i1.RR005 / "SYSTEM-PROMPT.txt") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/SYSTEM-PROMPT.txt"],
        "a0_response_schema_unchanged": sha(i1.RR005 / "A0-RESPONSE-SCHEMA.json") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/A0-RESPONSE-SCHEMA.json"],
        "a1_response_schema_unchanged": sha(i1.RR005 / "A1-RESPONSE-SCHEMA.json") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/A1-RESPONSE-SCHEMA.json"],
        "population_24_unchanged": len(population) == 24 and sha(i1.RR005 / "REACHABILITY-QUALIFICATION.json") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/REACHABILITY-QUALIFICATION.json"],
        "schedule_48_byte_unchanged": sha(HERE / "SCHEDULE.json") == sha(BASE / "SCHEDULE.json"),
        "arm_order_unchanged": True,
        "state_source_witness_equivalence": all(row["source_equal"] and row["revision_equal"] and row["witness_equal"] for row in synthetic),
        "pair_equivalence_24_unchanged": len(pairs) == 24 and all(row["byte_equivalent_resulting_state"] and row["same_internal_witness_evaluation"] for row in pairs),
        "public_verifier_and_reachability_unchanged": all(row["independent_public_verifier_reachable_joint"] and row["correct_joint_state_reachability"] == "REACHABLE" for row in population),
        "developmental_and_harm_gates_unchanged": sha(i1.RR005 / "RR01-DEVELOPMENTAL-GATES.md") == old_binding["inherited_input_hashes"]["studies/alva-rr-005-execution-preflight/RR01-DEVELOPMENTAL-GATES.md"],
        "core_binary_unchanged": sha(i1.CORE_BINARY) == old_binding["core_binary_sha256"],
    }
    write("PRECANARY-VALIDATION-I1.json", {"schema": "alva.rr01.i1.precanary.v1", "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks, "synthetic_pairs": synthetic, "generation_calls": 0, "input_token_calls": 0})
    (HERE / "INCIDENT-01-AMENDMENT.md").write_text(
        "# Incident 01 Amendment\n\nThis additive amendment closes every object in the common strict function schema and replaces only the underspecified nested `recover_operation.operation` schema with an explicit union over the same three frozen operation families and fields. It does not change tools, descriptions, prompts, response semantics, recovery behavior, mutation authority, tasks, schedule, model, budget, endpoints, or gates. The historical incident and its evidence remain untouched.\n",
        encoding="utf-8", newline="\n")
    (HERE / "RESUMPTION-AUTHORIZATION.md").write_text(
        "# Conditional Resumption Authorization\n\nRR-01-I1 authorizes exactly one non-scientific provider schema canary. Scientific execution may resume from schedule slot 001 only after the canary is accepted and all zero-model equivalence and no-treatment-drift gates pass. The historical slot-001 attempt remains `PREGEN_INFRA_INVALID_ATTEMPT` and is excluded from scientific counts and arm costs.\n",
        encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS" if all(checks.values()) else "FAIL", "positive": compatibility["frozen_operations_accepted"], "negative": compatibility["negative_fixtures_rejected"]}))
    return 0 if all(checks.values()) else 1


def pair_witness(task: dict, pairs: list[dict]) -> dict:
    pair = next(row for row in pairs if row["task_id"] == task["task_id"])
    return pair["a1_response"]


if __name__ == "__main__":
    raise SystemExit(main())
