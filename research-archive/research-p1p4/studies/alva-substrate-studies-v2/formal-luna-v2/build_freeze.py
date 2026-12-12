#!/usr/bin/env python3
"""Build the deterministic, zero-model ALVA V2 Luna formal package."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path


START_HEAD = "1e56737acc593a4ec216cef89b5f2221da107404"
CANONICAL_BINARY_SHA256 = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
CANONICAL_BINARY_VERSION = "alva 0.14.1-preview.2"
MODEL_CONTRACT_SHA256 = "b48d7521f25d4c8034abebafbff0691da2eff35f3043a2118f0eca0eaa080414"
TASK_MANIFEST_SHA256 = "4758aca4830c3569c02921dfa3a3d4c0d238fb7cce64af7e315ca7d55d720d3f"
GOVERNANCE_AMENDMENT_SHA256 = "a3cf92597fbd23cd88165a85d7179940a339d8f3c801bf9f16c0421f72d9333d"
SCHEDULE_DOMAIN = "ALVA-V2-FORMAL-SCHEDULE-LUNA-V2"
EXPECTED = {"SS1-V2": 720, "SS2-V2": 864, "SS3-V2": 864}


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def write_json(path: Path, value: object) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    path.write_bytes(data)
    return sha_bytes(data)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def tree_sha(root: Path) -> str:
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rows.append(path.relative_to(root).as_posix().encode() + b"\0" + path.read_bytes())
    return sha_bytes(b"\n".join(rows))


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    args = ap.parse_args()
    repo, binary = args.repo_root.resolve(), args.binary.resolve()
    here = Path(__file__).resolve().parent
    pilot_dir = here.parent / "pilot-luna-v2"
    sys.path.insert(0, str(pilot_dir))
    import build_freeze as pilot

    if subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", START_HEAD, "HEAD"]).returncode:
        raise RuntimeError("STOP_REQUIRED_START_STATE_MISMATCH")
    if git(repo, "rev-parse", START_HEAD + "^") != "9a77a5909075139dd579a2cbc6cb5011a4b57178":
        raise RuntimeError("STOP_REQUIRED_START_PARENT_MISMATCH")
    if sha_file(binary) != CANONICAL_BINARY_SHA256:
        raise RuntimeError("HOLD_V2_CANONICAL_BINARY_MISMATCH")
    version = subprocess.check_output([str(binary), "--version"], text=True).strip()
    if version != CANONICAL_BINARY_VERSION:
        raise RuntimeError("HOLD_V2_CANONICAL_BINARY_VERSION_MISMATCH")

    freeze_dir, packages_dir = here / "freeze", here / "visible-packages"
    freeze_dir.mkdir(parents=True, exist_ok=True)
    packages_dir.mkdir(parents=True, exist_ok=True)
    du = here.parent / "deterministic-universe"
    pilot_freeze = pilot_dir / "freeze"

    contract_src = pilot_freeze / "V2-PILOT-LUNA-MODEL-CONTRACT.json"
    instructions_src = pilot_freeze / "V2-PILOT-COMMON-INSTRUCTIONS.txt"
    task_manifest_src = pilot_freeze / "V2-TASK-STATEMENT-MANIFEST.json"
    governance = repo / "reports/v2/formal-admission-governance/FORMAL-ADMISSION-GOVERNANCE-AMENDMENT.json"
    if sha_file(contract_src) != MODEL_CONTRACT_SHA256 or sha_file(task_manifest_src) != TASK_MANIFEST_SHA256:
        raise RuntimeError("HOLD_V2_FROZEN_MODEL_OR_TASK_BYTES_MISMATCH")
    if sha_file(governance) != GOVERNANCE_AMENDMENT_SHA256:
        raise RuntimeError("HOLD_V2_GOVERNANCE_BYTES_MISMATCH")
    shutil.copyfile(contract_src, freeze_dir / "V2-FORMAL-LUNA-MODEL-CONTRACT.json")
    shutil.copyfile(instructions_src, freeze_dir / "V2-FORMAL-COMMON-INSTRUCTIONS.txt")

    membership_paths = {
        "SS1-V2": du / "frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
        "SS2-V2": du / "SS2-V2R1-MEMBERSHIP-FREEZE.json",
        "SS3-V2": du / "SS3-V2R1-MEMBERSHIP-FREEZE.json",
    }
    memberships = {study: read_json(path) for study, path in membership_paths.items()}
    formal_ids = {study: [x["candidate_id"] for x in value["memberships"] if x.get("study", study) == study and x["membership"] == "FORMAL"] for study, value in memberships.items()}
    if {k: len(v) for k, v in formal_ids.items()} != {"SS1-V2": 120, "SS2-V2": 96, "SS3-V2": 72}:
        raise RuntimeError("HOLD_V2_FORMAL_MEMBERSHIP_COUNT_MISMATCH")
    membership_by_id = {x["candidate_id"]: x for value in memberships.values() for x in value["memberships"]}

    task_manifest = read_json(task_manifest_src)
    tasks = {x["candidate_id"]: x for x in task_manifest["entries"]}
    rows = []
    for cid in formal_ids["SS1-V2"]:
        for arm in ("V", "C"):
            for replicate in (1, 2, 3):
                rows.append({"study": "SS1-V2", "candidate_id": cid, "arm": arm, "replicate": replicate, "interleaving": None, "agent_role": None})
    for cid in formal_ids["SS2-V2"]:
        for arm in ("P", "S", "R"):
            for replicate in (1, 2, 3):
                rows.append({"study": "SS2-V2", "candidate_id": cid, "arm": arm, "replicate": replicate, "interleaving": None, "agent_role": None})
    for cid in formal_ids["SS3-V2"]:
        for interleaving in ("W1_THEN_W2", "W2_THEN_W1", "CONCURRENT"):
            for arm in ("G", "A"):
                for role in ("WRITER_1", "WRITER_2"):
                    rows.append({"study": "SS3-V2", "candidate_id": cid, "arm": arm, "replicate": None, "interleaving": interleaving, "agent_role": role})

    membership_binding = "|".join(memberships[s]["membership_sha256"] for s in ("SS1-V2", "SS2-V2", "SS3-V2"))
    seed_material = "|".join((SCHEDULE_DOMAIN, membership_binding, MODEL_CONTRACT_SHA256, TASK_MANIFEST_SHA256))
    for row in rows:
        identity = json.dumps(row, sort_keys=True, separators=(",", ":"))
        row["session_id"] = "LUNA-V2-FORMAL-" + sha_bytes((seed_material + "|" + identity).encode())[:24].upper()
        row["sort_key"] = sha_bytes((seed_material + "|ORDER|" + identity).encode())
    rows.sort(key=lambda x: x.pop("sort_key"))
    for ordinal, row in enumerate(rows, 1):
        row["execution_ordinal"] = ordinal
        row["stratum"] = int(tasks[row["candidate_id"]]["stratum"])
        row["model_contract_sha256"] = MODEL_CONTRACT_SHA256
    if len(rows) != 2448 or len({x["session_id"] for x in rows}) != 2448 or dict(Counter(x["study"] for x in rows)) != EXPECTED:
        raise RuntimeError("HOLD_V2_FORMAL_SCHEDULE_INVALID")

    schedule = {
        "schema_version": "alva-v2-formal-schedule-luna-v2",
        "status": "FROZEN_PASS",
        "domain": SCHEDULE_DOMAIN,
        "expected_counts": EXPECTED,
        "total_sessions": 2448,
        "ss3_integrated_groups": 432,
        "immutable_input_hashes": {
            "ss1_membership": memberships["SS1-V2"]["membership_sha256"],
            "ss2_r1_membership": memberships["SS2-V2"]["membership_sha256"],
            "ss3_r1_membership": memberships["SS3-V2"]["membership_sha256"],
            "model_contract": MODEL_CONTRACT_SHA256,
            "task_manifest": TASK_MANIFEST_SHA256,
            "governance_amendment_05": GOVERNANCE_AMENDMENT_SHA256,
        },
        "rows": rows,
    }
    schedule_sha = write_json(freeze_dir / "V2-FORMAL-SCHEDULE.json", schedule)

    package_entries, dry_rows = [], []
    initial_hashes: dict[str, str] = {}
    leakage_terms = ["candidate_seed", "study_seed", "graph_motif", "mechanically_impacted_nodes", "conflict_truth", "Tstar", "T1_then_T2", "T2_then_T1", "Mechanical Impact Oracle", "correctness oracle", "membership disposition", "OPENAI_API_KEY", "Authorization", "sk-"]
    allowed_tools = {x["name"] for x in pilot.READ_TOOLS + pilot.SS1_VERBOSE_TOOLS + pilot.SS1_COMPACT_TOOLS}
    ids_and_paths = set()
    for row in rows:
        cid, study, arm = row["candidate_id"], row["study"], row["arm"]
        task = tasks[cid]
        task_path = repo / task["task_path"]
        if study == "SS1-V2":
            candidate = du / "frozen-universe/candidates/SS1-V2" / cid
            initial = candidate / "P0"
            payload = {"profile": "verbose-v1" if arm == "V" else "compact-v1", "semantic_atoms": ["source", "diagnostics", "text_patch", "project_check"]}
            tools = pilot.SS1_VERBOSE_TOOLS if arm == "V" else pilot.SS1_COMPACT_TOOLS
            verifier = pilot_dir / "model_stage_task_verifier.py"
        elif study == "SS2-V2":
            q = du / "ss2-population-r1/frozen-population/qualification-evidence" / cid
            initial = q / "treatment-state"
            diagnostic = read_json(q / "ADAPTED-DIAGNOSTIC.json")
            atoms = [{"kind": k, "value": diagnostic[k]} for k in sorted(diagnostic)]
            payload = {"diagnostic_plain": "\n".join(f"{x['kind']}: {json.dumps(x['value'], sort_keys=True)}" for x in atoms)} if arm == "P" else {"diagnostic_atoms": atoms}
            if arm == "R":
                payload["repair_closure_read_only"] = read_json(q / "REPAIR-CLOSURE.json")
            tools, verifier = pilot.READ_TOOLS, pilot_dir / "model_stage_task_verifier.py"
        else:
            candidate = du / "ss3-population-r1/frozen-population/candidates" / cid
            initial = candidate / "P0"
            payload = {"authority": "ordinary_text_git" if arm == "G" else "alva_transactional_substrate", "common_observer": True, "permitted_event_envelope": ["accepted_commit", "rejected_commit", "stale_revision", "cas_conflict", "transaction_abort", "git_merge_conflict"]}
            tools, verifier = pilot.READ_TOOLS, du / "ss3-population-r1/ss3_r1_final_verifier.py"
        writer_path = None
        if study == "SS3-V2":
            writer_path = pilot_dir / "task-statements" / study / cid / ("WRITER-1-TASK.txt" if row["agent_role"] == "WRITER_1" else "WRITER-2-TASK.txt")
        if cid not in initial_hashes:
            initial_hashes[cid] = tree_sha(initial)
        initial_sha = initial_hashes[cid]
        visible = {**row, "common_instructions": instructions_src.read_text(encoding="utf-8"), "task_statement": task_path.read_text(encoding="utf-8"), "writer_subtask": writer_path.read_text(encoding="utf-8") if writer_path else None, "arm_payload": payload, "tools": tools, "budget": {"total_provider_tokens": 120000, "output_tokens": 32768, "wallclock_seconds": 1200}, "termination": ["COMPLETED", "MODEL_DECLARED_COMPLETE", "SESSION_BUDGET_EXHAUSTED", "SESSION_WALLCLOCK_EXHAUSTED", "PROVIDER_FATAL_ERROR", "HARNESS_FATAL_ERROR"]}
        visible_bytes = canonical(visible)
        leaked = [term for term in leakage_terms if term.lower().encode() in visible_bytes.lower()]
        output_rel = f"studies/alva-substrate-studies-v2/formal-luna-v2/results/session-state/{row['session_id']}.json"
        package_path = packages_dir / f"{row['session_id']}.json"
        package_sha = write_json(package_path, visible)
        checks = {
            "task_projection_resolves": task_path.is_file() and sha_file(task_path) == task["task_sha256"],
            "arm_input_resolves": initial.is_dir() and initial_sha == task["initial_state_sha256"],
            "verifier_resolves": verifier.is_file(),
            "candidate_membership_valid": cid in membership_by_id,
            "formal_membership_only": membership_by_id[cid]["membership"] == "FORMAL",
            "r0_excluded": "R0" not in cid,
            "output_path_unique": output_rel not in ids_and_paths,
            "session_id_unique": row["session_id"] not in ids_and_paths,
            "ss3_binding_valid": study != "SS3-V2" or (writer_path is not None and writer_path.is_file()),
            "hidden_information_absent": not leaked,
            "forbidden_tools_absent": all(t["name"] in allowed_tools for t in tools),
            "treatment_state_hash_matches": initial_sha == task["initial_state_sha256"],
        }
        ids_and_paths.update((output_rel, row["session_id"]))
        if not all(checks.values()):
            raise RuntimeError("HOLD_V2_FORMAL_DRY_RUN_POSITION_FAILURE:" + row["session_id"] + ":" + json.dumps(checks, sort_keys=True))
        package_entries.append({**row, "visible_package_path": package_path.relative_to(repo).as_posix(), "visible_package_sha256": package_sha, "expected_output_path": output_rel, "initial_state_sha256": initial_sha, "task_statement_sha256": task["task_sha256"], "subtask_statement_sha256": sha_file(writer_path) if writer_path else None, "arm_payload_sha256": sha_bytes(canonical(payload)), "tool_schema_sha256": sha_bytes(canonical(tools)), "verifier_sha256": sha_file(verifier), "instructions_sha256": sha_file(instructions_src)})
        dry_rows.append({"session_id": row["session_id"], "status": "PASS", "checks": checks})

    groups = defaultdict(list)
    for row in rows:
        if row["study"] == "SS3-V2":
            groups[(row["candidate_id"], row["interleaving"], row["arm"])].append(row["agent_role"])
    if len(groups) != 432 or any(sorted(v) != ["WRITER_1", "WRITER_2"] for v in groups.values()):
        raise RuntimeError("HOLD_V2_FORMAL_SS3_GROUP_BINDING_FAILURE")

    harness_sha = sha_file(here / "run_formal.py")
    package_manifest = {"schema_version": "alva-v2-formal-execution-package-manifest-v1", "status": "FROZEN_PASS", "session_count": 2448, "ss3_integrated_groups": 432, "harness_sha256": harness_sha, "counts_by_study": EXPECTED, "entries": package_entries}
    package_sha = write_json(freeze_dir / "V2-FORMAL-EXECUTION-PACKAGE-MANIFEST.json", package_manifest)
    validation = {"schema_version": "alva-v2-formal-harness-validation-v1", "status": "PASS_2448_OF_2448", "dry_run": "PASS_2448_OF_2448", "evaluated_model_calls": 0, "responses_generation_requests": 0, "ss3_groups": 432, "r0_positions": 0, "nonformal_positions": 0, "rows": dry_rows}
    validation_sha = write_json(freeze_dir / "V2-FORMAL-HARNESS-VALIDATION.json", validation)
    result_schema = {"schema_version": "alva-v2-formal-result-hash-schema-v1", "session_identity": ["study", "candidate_id", "arm", "replicate", "interleaving", "agent_role", "session_id"], "raw_response_binding": ["local_request_id", "request_body_sha256", "raw_response_sha256", "response_id", "response_model", "usage"], "exactly_once": "sealed session-state reused; raw response files never overwritten", "retry_policy": {"transport_retries": 2, "backoff_seconds": [2, 8]}, "resume_policy": "verify and reuse sealed session state"}
    result_schema_sha = write_json(freeze_dir / "V2-FORMAL-RESULT-HASH-SCHEMA.json", result_schema)
    freeze = {"schema_version": "alva-v2-formal-execution-freeze-v1", "status": "FROZEN_PASS", "formal_execution": "AUTHORIZED_AFTER_FREEZE_COMMIT_PUSH", "confirmatory_scientific_analysis": "NOT_STARTED", "start_head": START_HEAD, "canonical_binary_sha256": CANONICAL_BINARY_SHA256, "canonical_binary_version": CANONICAL_BINARY_VERSION, "governance_amendment_05_sha256": GOVERNANCE_AMENDMENT_SHA256, "task_manifest_sha256": TASK_MANIFEST_SHA256, "model_contract_sha256": MODEL_CONTRACT_SHA256, "schedule_sha256": schedule_sha, "execution_package_sha256": package_sha, "harness_validation_sha256": validation_sha, "result_hash_schema_sha256": result_schema_sha, "harness_sha256": harness_sha, "counts_by_study": EXPECTED, "total_sessions": 2448, "ss3_integrated_groups": 432, "evaluated_model_calls": 0, "responses_generation_requests": 0, "dry_run": "PASS_2448_OF_2448", "credential_source": "PROCESS_ENVIRONMENT"}
    freeze_sha = write_json(freeze_dir / "V2-FORMAL-EXECUTION-FREEZE.json", freeze)
    sum_paths = sorted([p for p in freeze_dir.iterdir() if p.is_file() and p.name != "SHA256SUMS"] + list(packages_dir.glob("*.json")))
    (freeze_dir / "SHA256SUMS").write_text("".join(f"{sha_file(p)}  {p.relative_to(here).as_posix()}\n" for p in sum_paths), encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS", "sessions": EXPECTED, "total": 2448, "ss3_groups": 432, "dry_run": validation["status"], "schedule_sha256": schedule_sha, "task_manifest_sha256": TASK_MANIFEST_SHA256, "model_contract_sha256": MODEL_CONTRACT_SHA256, "execution_package_sha256": package_sha, "formal_package_freeze_sha256": freeze_sha}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
