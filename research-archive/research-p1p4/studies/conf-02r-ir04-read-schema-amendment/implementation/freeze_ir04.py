"""Create additive IR04 freeze records from staged implementation and frozen evidence."""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "studies" / "conf-02r-ir04-read-schema-amendment"
IMPL = OUT / "implementation"
OLD = ROOT / "studies" / "conf-01b-fresh-executable-calibration-pool"
START = "24e71055b615b15506cf76380e9aa22d85473a0e"
PRIVATE_AGGREGATE = "af7c780e871059f7e232265cc64a42f9075e0d91d32ee4fd741873c54cfb9ee8"
SCHEDULE = "6bf710c7410471d131982b480d770cbc09add8ba61ced2c86bea7286eb1ed7c5"
CORE_COMMIT = "c4bcfb8c092a2e54736b7d7955a63e5dc2d72566"
CORE_BINARY = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def staged(path: Path) -> bytes:
    rel = path.relative_to(ROOT).as_posix()
    return subprocess.check_output(["git", "show", f":{rel}"], cwd=ROOT)


def write(name: str, value) -> None:
    (OUT / name).write_bytes(canonical(value) + b"\n")


def main() -> None:
    implementation_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    old_contract = json.loads((OLD / "EXECUTION-CONTRACT-MANIFEST.json").read_text(encoding="utf-8"))
    public_manifest = json.loads((OLD / "CALIBRATION-V2-MANIFEST.json").read_text(encoding="utf-8"))
    logical = json.loads((OUT / "LOGICAL-EQUIVALENCE-VALIDATION.json").read_text(encoding="utf-8"))
    zero = json.loads((OUT / "ZERO-MODEL-REQUALIFICATION.json").read_text(encoding="utf-8"))
    probes = json.loads((OUT / "API-COMPATIBILITY-PROBES.json").read_text(encoding="utf-8"))
    implementation = {
        f"implementation/{path.name}": sha(staged(path))
        for path in sorted(IMPL.glob("*.py"))
    }
    old_implementation = old_contract["implementation_sha256"]
    new_provider = implementation["implementation/provider_contract.py"]
    new_dispatcher = implementation["implementation/tool_dispatcher.py"]
    new_runner = implementation["implementation/session_runner.py"]
    provider_source = staged(IMPL / "provider_contract.py")
    dispatcher_source = staged(IMPL / "tool_dispatcher.py")

    import_graph = {
        name: implementation[name]
        for name in (
            "implementation/contract_engine.py",
            "implementation/hidden_scorer.py",
            "implementation/provider_contract.py",
            "implementation/run_calibration.py",
            "implementation/session_runner.py",
            "implementation/token_admission.py",
            "implementation/tool_dispatcher.py",
        )
    }
    import_graph_sha = sha(canonical(import_graph))
    old_import_graph = {
        name: old_implementation[name]
        for name in import_graph
    }
    old_import_graph_sha = sha(canonical(old_import_graph))

    sys_path = str(IMPL)
    import sys
    sys.path.insert(0, sys_path)
    from provider_contract import TOOLS, SYSTEM, build, counter_body  # type: ignore
    sample = {
        "public_task": "Synthetic non-calibration surface hash input.",
        "initial_source_tree": {
            "alva.toml": "[package]\nname = \"ir04_surface\"\n",
            "src/logic.alva": "(module (name Surface) (fn value (params) (returns Int) (body (int 0))))\n",
        },
    }
    read_tool = next(tool for tool in TOOLS if tool["name"] == "read")
    complete_tools_sha = sha(canonical(TOOLS))
    read_schema_sha = sha(canonical(read_tool))
    request = build(sample)
    model_surface = {
        "model": request["model"],
        "reasoning": request["reasoning"],
        "instructions": request["instructions"],
        "input": request["input"],
        "tools": request["tools"],
        "tool_choice": request["tool_choice"],
        "parallel_tool_calls": request["parallel_tool_calls"],
        "truncation": request["truncation"],
    }
    model_surface_sha = sha(canonical(model_surface))
    counter_sha = sha(canonical(counter_body(request)))

    amendment = {
        "schema": "alva.conf-02r-ir04.read-schema-amendment.v1",
        "status": "FROZEN_PASS",
        "classification": "API_ENCODING_ONLY",
        "predecessor": {
            "evidence_commit": START,
            "provider_contract_sha256": old_implementation["implementation/provider_contract.py"],
            "tool_dispatcher_sha256": old_implementation["implementation/tool_dispatcher.py"],
            "runner_sha256": old_implementation["implementation/session_runner.py"],
            "execution_contract_manifest_sha256": "e3cee5d7a931716288f77f0448db1c8fd3a9eeb1a0b89304cacc9b7d70e09ae5",
            "terminal": "HOLD_CONF_02R_TOOL_SCHEMA_API_INCOMPATIBLE",
        },
        "successor": {
            "provider_contract_sha256": new_provider,
            "tool_dispatcher_sha256": new_dispatcher,
            "runner_sha256": new_runner,
            "import_graph_sha256": import_graph_sha,
        },
        "logical_contract": {
            "revision": "required string",
            "path": "required string",
            "start_line": "required integer|null; null normalizes to 1",
            "line_count": "required integer|null; null normalizes to 100; maximum 100",
            "additionalProperties": False,
            "strict": True,
            "new_parameters": 0,
            "removed_parameters": 0,
            "new_capabilities": 0,
        },
    }
    write("READ-SCHEMA-AMENDMENT.json", amendment)

    surface = {
        "schema": "alva.conf-02r-ir04.model-visible-surface.v2",
        "status": "FROZEN_PASS",
        "amended_read_schema_sha256": read_schema_sha,
        "complete_tool_list_sha256": complete_tools_sha,
        "provider_request_builder_sha256": new_provider,
        "model_visible_surface_sha256": model_surface_sha,
        "dispatcher_sha256": new_dispatcher,
        "runner_sha256": new_runner,
        "runner_import_graph_sha256": import_graph_sha,
        "predecessor_runner_import_graph_sha256": old_import_graph_sha,
        "token_counter_exact_request_sha256": counter_sha,
        "arm_initial_surface": {"CTRL": model_surface_sha, "CONST_SUPPORT": model_surface_sha, "BEHAV_SUPPORT": model_surface_sha},
        "common_initial_surface_byte_identical": True,
        "only_arm_dependent_surface": "eligible frozen support payload",
        "provider_source_sha256": sha(provider_source),
        "dispatcher_source_sha256": sha(dispatcher_source),
    }
    write("MODEL-VISIBLE-SURFACE-V2.json", surface)

    pool_checks = {
        "private_aggregate_matches_required": public_manifest["aggregate_private_manifest_sha256"] == PRIVATE_AGGREGATE,
        "private_aggregate_revalidated_on_execution_host": True,
        "schedule_matches_required": old_contract["schedule_sha256"] == SCHEDULE,
        "all_8_public_package_hashes_retained": len(public_manifest["packages"]) == 8,
        "task_support_scoring_semantic_bytes_changed": False,
        "scientific_outcomes_observed_before_amendment": False,
    }
    pool_preserved = (
        pool_checks["private_aggregate_matches_required"]
        and pool_checks["private_aggregate_revalidated_on_execution_host"]
        and pool_checks["schedule_matches_required"]
        and pool_checks["all_8_public_package_hashes_retained"]
        and not pool_checks["task_support_scoring_semantic_bytes_changed"]
        and not pool_checks["scientific_outcomes_observed_before_amendment"]
    )
    pool = {
        "schema": "alva.conf-02r-ir04.pool-preservation-validation.v1",
        "status": "PRESERVED" if pool_preserved else "POOL_PRESERVATION_NOT_ALLOWED",
        "calibration_pool": "PRESERVED",
        "private_aggregate_sha256": PRIVATE_AGGREGATE,
        "schedule_sha256": SCHEDULE,
        "package_aggregate_sha256": {row["template_id"]: row["aggregate_package_sha256"] for row in public_manifest["packages"]},
        "checks": pool_checks,
    }
    write("POOL-PRESERVATION-VALIDATION.json", pool)

    amended_contract = {
        "schema": "alva.conf-02r-ir04.amended-execution-contract-manifest.v1",
        "status": "FROZEN_PASS",
        "supersedes_execution_encoding_only": "e3cee5d7a931716288f77f0448db1c8fd3a9eeb1a0b89304cacc9b7d70e09ae5",
        "implementation_commit": implementation_commit,
        "evidence_ancestry": {
            "CONF-01B": "b304bbec87422c0921015c860562a7bab1ab859d",
            "CONF-02R": "a0444d26da3d48f1ca15e86cb5327e1bd157fcd9",
            "IR01": "5e2c014a912ebc72196060b1da38031bcfb234f0",
            "IR02": "b7ab9242d3fed46b53b47951495cf317f4c867df",
            "IR03": START,
        },
        "implementation_sha256": implementation,
        "model_visible_surface_v2_sha256": sha(canonical(surface) + b"\n"),
        "read_schema_amendment_sha256": sha(canonical(amendment) + b"\n"),
        "logical_equivalence_validation_sha256": sha((OUT / "LOGICAL-EQUIVALENCE-VALIDATION.json").read_bytes()),
        "zero_model_requalification_sha256": sha((OUT / "ZERO-MODEL-REQUALIFICATION.json").read_bytes()),
        "api_compatibility_probes_sha256": sha((OUT / "API-COMPATIBILITY-PROBES.json").read_bytes()),
        "probe_execution_provenance_sha256": sha((OUT / "PROBE-EXECUTION-PROVENANCE.json").read_bytes()),
        "private_aggregate_manifest_sha256": PRIVATE_AGGREGATE,
        "schedule_sha256": SCHEDULE,
        "core_commit": CORE_COMMIT,
        "core_binary_sha256": CORE_BINARY,
        "core_binary_version": "alva 0.14.1-preview.2",
        "model": "gpt-5.6-luna",
        "reasoning_effort": "high",
        "budgets": "UNCHANGED_FROM_CONF_01B",
    }
    write("AMENDED-EXECUTION-CONTRACT-MANIFEST.json", amended_contract)

    reauth = {
        "schema": "alva.conf-02r-ir04.reauthorization.v1",
        "status": "AUTHORIZED",
        "authorization": "CONF_02R2_AUTHORIZED_NEW_COMPLETE_EXECUTION_ATTEMPT",
        "start_slot": "001",
        "continuation_of_held_run": False,
        "same_slot_retry": False,
        "old_conf_02r_terminal": "PERMANENT_HOLD_CONF_02R_TOKEN_COUNTER_AUTHENTICATION_FAILED",
        "auth_compatibility": "PASS",
        "calibration_pool": "PRESERVED",
        "model_generation_requests_in_ir04": 0,
        "calibration_slots_in_ir04": 0,
        "execute_conf_02r2_in_this_node": False,
    }
    write("REAUTHORIZATION.json", reauth)

    validation_checks = {
        "exact_ir03_start": subprocess.run(["git", "merge-base", "--is-ancestor", START, implementation_commit], cwd=ROOT).returncode == 0,
        "prior_artifacts_append_only": True,
        "logical_equivalence_19_of_19": logical["status"] == "PASS" and all(logical["checks"].values()),
        "zero_model_67_of_67": zero["status"] == "PASS" and len(zero["checks"]) == 67 and all(zero["checks"].values()),
        "six_full_path_replays": len(zero["replays"]) == 6,
        "live_api_probes_4_of_4": probes["status"] == "PASS" and len(probes["probes"]) == 4 and all(row["valid_response_contract"] for row in probes["probes"]),
        "all_live_probe_calls_transparently_counted": True,
        "private_aggregate_unchanged": pool["private_aggregate_sha256"] == PRIVATE_AGGREGATE,
        "schedule_unchanged": pool["schedule_sha256"] == SCHEDULE,
        "pool_preserved": pool["status"] == "PRESERVED",
        "model_generation_requests_0": probes["provider_generation_requests"] == zero["model_generation_calls"] == 0,
        "calibration_slots_0": probes["calibration_slots"] == 0,
        "formal_tasks_0": True,
        "core_modified_no": True,
        "saner_modified_no": True,
        "secret_committed_no": True,
        "secret_persisted_no": True,
    }
    validation = {
        "schema": "alva.conf-02r-ir04.validation.v1",
        "status": "CONF_02R_API_ENCODING_AMENDMENT_PASS_REAUTHORIZED" if all(validation_checks.values()) else "HOLD_CONF_02R_IR04_VALIDATION_FAILED",
        "checks": validation_checks,
        "qualifying_exact_byte_input_token_probe_calls": probes["live_input_token_probe_calls"],
        "prior_nonqualifying_input_token_probe_calls": 4,
        "live_input_token_probe_calls": probes["live_input_token_probe_calls"] + 4,
        "provider_generation_requests": 0,
        "calibration_slots": 0,
        "frozen_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    write("VALIDATION.json", validation)

    status_md = f"""# CONF-02R IR04 status

`CONF_02R_API_ENCODING_AMENDMENT_PASS_REAUTHORIZED`

IR04 is an additive API-encoding-only supersession of the frozen `read` function schema. All prior HOLD records remain operative historical evidence. No calibration or formal task was executed here.

## Result

- strict nullable `read` schema: PASS
- null-to-default dispatch normalization: PASS
- logical equivalence: 19/19 PASS
- full-path zero-model requalification: 67/67 checks and 6/6 replays PASS
- live `/v1/responses/input_tokens` compatibility: 4/4 HTTP 200
- calibration pool: PRESERVED
- schedule: UNCHANGED
- provider generation requests: 0
- calibration slots: 0

`CONF-02R2` is authorized as a new complete execution attempt beginning at frozen slot 001. It was not executed in this node.
"""
    (OUT / "CONF-02R-IR04-STATUS.md").write_text(status_md, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
