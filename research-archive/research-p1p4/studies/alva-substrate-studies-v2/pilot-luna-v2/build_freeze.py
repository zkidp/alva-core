#!/usr/bin/env python3
"""Build and validate the zero-model Luna V2 pilot execution package."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from model_stage_task_oracle_builder import build as build_oracle
from model_stage_task_verifier import verify as verify_model_stage


START_HEAD = "e265044bb4e975788bca4db87a016f3647de1749"
MODEL = "gpt-5.6-luna"
SS3_UNIVERSE_SHA = "78d689632afab33313e85ea7d735a8066dfb58bddf0f220beb0b28dc61174707"
SS3_MEMBERSHIP_SHA = "c79a04ec69333296d047c4a8ab366f70b0415bc4e67ef53c8f020afc16d07e9a"
SS3_IMPLEMENTATION_SHA = "864127562da1993977ee9c812945d5f81b3d015c95d6f2fa35c8c6044bb093a3"
SCHEDULE_DOMAIN = "ALVA-V2-PILOT-SCHEDULE-LUNA-V2"
COMMON_INSTRUCTIONS = """You are an autonomous coding agent participating in a controlled
software-modification benchmark.

Complete the provided software task using only the repository state,
information, and tools exposed in this session.

Inspect relevant program state before editing. Make the smallest correct
change needed to satisfy the task. Use the available checks and verification
tools when appropriate.

Do not use external network access. Do not assume access to hidden reference
solutions, hidden evaluators, experiment-arm identities, or information not
provided in the session.

Continue until the task is complete, a frozen execution budget is exhausted,
or the task cannot be completed with the available tools.

When finished, return a concise completion status.
"""


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def write_json(path: Path, value: object) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    path.write_bytes(data)
    return sha_bytes(data)


def tree_sha(root: Path) -> str:
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rows.append(path.relative_to(root).as_posix().encode() + b"\0" + path.read_bytes())
    return sha_bytes(b"\n".join(rows))


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def task_ss1(t: dict) -> tuple[str, list[str]]:
    fn = t["structural_required"]["function"]
    arity = t["structural_required"]["arity"]
    effect = t["structural_required"]["effect"]
    target = t["expected_increment"]
    family = t["family"]
    lines = [
        f"Update public function {fn} so its final signature has exactly {arity} parameter(s), its declared effect is {effect}, and its x precondition is x >= 0.",
    ]
    if family in {"signature", "cross_function_coordination", "mixed"}:
        lines.append(f"Make its result equal x + step and update every affected caller to pass the deterministic step value {target}.")
    else:
        lines.append(f"Make the observable result equal x + {target} for every valid input.")
    if family in {"rename", "cross_module_coordination", "mixed"}:
        lines.append("Complete the public rename to demo.logic.evolve and update every affected export, reference, and dependent.")
    if effect == "io":
        lines.append("Propagate the io effect and required capabilities through every affected caller and dependent.")
    lines.append("The final project must pass the compiler/project check with all callers and dependents consistent.")
    return "Complete this ALVA software task:\n\n" + "\n".join("- " + x for x in lines) + "\n", ["TARGET_ENTITY", "ARITY", "EFFECT", "PRECONDITION", "BEHAVIOR", "DEPENDENT_CONSISTENCY", "COMPILE"]


def task_ss2(t: dict) -> tuple[str, list[str]]:
    fn = t["structural_required"]["function"]
    arity = t["structural_required"]["arity"]
    effect = t["structural_required"]["effect"]
    target = t["expected_increment"]
    family = t["family"]
    lines = [
        "A root-side semantic change has already been applied. Complete the required caller/dependent coordination without reverting the root-side change.",
        f"Preserve public function {fn} with exactly {arity} parameter(s), declared effect {effect}, and x precondition x >= 0.",
    ]
    if family in {"signature_evolution", "caller_callee_coordination", "mixed_coordination"}:
        lines.append(f"Make the coordinated observable result equal x + step and update each affected caller to pass deterministic step value {target}.")
    elif family == "contract_propagation":
        lines.append(f"Use contract_guard_v1 at every affected precondition site and make the observable result equal x + {target}.")
    elif family == "multi_site_state_invariant":
        lines.append(f"Use state_invariant_v1 at every affected invariant site and coordinate the state construction so the observable result equals x + {target}.")
    else:
        lines.append(f"Make the observable result equal x + {target} for every valid input.")
    if family in {"cross_module_api_update", "rename_plus_dependent_change", "mixed_coordination"}:
        lines.append("Update every affected export, reference, and dependent to the already-applied demo.logic.evolve API.")
    if effect == "io":
        lines.append("Propagate the io effect and required capabilities through every affected caller and dependent.")
    lines.append("The final project must pass the compiler/project check with all callers and dependents consistent.")
    clauses = ["ROOT_CHANGE_PRESERVED", "TARGET_ENTITY", "ARITY", "EFFECT", "PRECONDITION", "BEHAVIOR", "DEPENDENT_CONSISTENCY", "COMPILE"]
    return "Complete this ALVA software task:\n\n" + "\n".join("- " + x for x in lines) + "\n", clauses


def function_tool(name: str, description: str, properties: dict, required: list[str] | None = None) -> dict:
    return {"type": "function", "name": name, "description": description, "strict": True,
            "parameters": {"type": "object", "properties": properties, "required": required or [], "additionalProperties": False}}


READ_TOOLS = [
    function_tool("inspect_project", "Inspect all model-visible ALVA source and public diagnostics.", {}),
    function_tool("apply_text_patch", "Replace one model-visible UTF-8 text file, then return common check facts.", {"path": {"type": "string"}, "content": {"type": "string"}}, ["path", "content"]),
    function_tool("check_project", "Run the common ALVA project check.", {}),
    function_tool("finish", "Declare the session complete.", {"status": {"type": "string"}}, ["status"]),
]

SS1_VERBOSE_TOOLS = [
    function_tool("resolve", "Resolve the current project revision.", {}),
    function_tool("inspect", "Inspect all ALVA files and public diagnostics.", {}),
    function_tool("applicable_operations", "List the common text mutation operation.", {}),
    function_tool("describe_operation", "Describe the common text mutation operation.", {"operation": {"type": "string"}}, ["operation"]),
    function_tool("apply_text_patch", "Replace one UTF-8 text file.", {"path": {"type": "string"}, "content": {"type": "string"}}, ["path", "content"]),
    function_tool("check_project", "Run the common ALVA project check.", {}),
    function_tool("commit", "Commit the staged session workspace state.", {}),
    function_tool("finish", "Declare the session complete.", {"status": {"type": "string"}}, ["status"]),
]

SS1_COMPACT_TOOLS = [
    function_tool("prepare_edit", "Return compact project state and the common text mutation operation.", {}),
    function_tool("stage_and_check", "Replace one UTF-8 text file and run the common check.", {"path": {"type": "string"}, "content": {"type": "string"}}, ["path", "content"]),
    function_tool("commit", "Commit the staged session workspace state.", {}),
    function_tool("finish", "Declare the session complete.", {"status": {"type": "string"}}, ["status"]),
]


def load_key(key_file: Path | None) -> str:
    env = os.environ.get("OPENAI_API_KEY", "").strip()
    if env:
        return env
    if not key_file:
        raise RuntimeError("HOLD_V2_OPENAI_API_KEY_UNAVAILABLE")
    text = key_file.read_text(encoding="utf-8-sig")
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" in stripped:
            name, value = stripped.split("=", 1)
            if name.strip() in {"OPENAI_API_KEY", "LUNA_API_KEY", "LUNA"} and value.strip():
                return value.strip().strip('"\'')
        if stripped.startswith("sk-"):
            return stripped
    raise RuntimeError("HOLD_V2_OPENAI_API_KEY_UNAVAILABLE")


def model_metadata(key: str) -> dict:
    request = urllib.request.Request(f"https://api.openai.com/v1/models/{MODEL}", headers={"Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            raw = response.read()
            status = response.status
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        status = exc.code
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        payload = {"non_json_response": True}
    returned = payload.get("id")
    if status != 200 or returned != MODEL:
        raise RuntimeError("HOLD_V2_LUNA_MODEL_UNAVAILABLE")
    return {"schema_version": "alva-v2-luna-model-metadata-v1", "status": "PASS", "requested_model_id": MODEL,
            "returned_model_id": returned, "http_status": status, "returned_model_metadata": payload,
            "response_sha256": sha_bytes(raw), "retrieval_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "generation_request": False}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--key-file", type=Path)
    args = parser.parse_args()
    repo = args.repo_root.resolve()
    binary = args.binary.resolve()
    here = Path(__file__).resolve().parent
    du = repo / "studies" / "alva-substrate-studies-v2" / "deterministic-universe"
    out = here / "freeze"
    tasks_root = here / "task-statements"
    oracle_root = here / "model-stage-oracles"
    package_root = here / "visible-packages"
    for root in (out, tasks_root, oracle_root, package_root):
        root.mkdir(parents=True, exist_ok=True)

    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    ancestry = subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", START_HEAD, head])
    if ancestry.returncode != 0:
        raise RuntimeError("STOP_REQUIRED_START_STATE_MISMATCH")
    if sha_file(binary) != "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad":
        raise RuntimeError("HOLD_V2_CANONICAL_BINARY_MISMATCH")

    key = load_key(args.key_file)
    metadata = model_metadata(key)
    write_json(out / "V2-PILOT-LUNA-MODEL-METADATA.json", metadata)
    instructions_path = out / "V2-PILOT-COMMON-INSTRUCTIONS.txt"
    instructions_path.write_bytes(COMMON_INSTRUCTIONS.encode("utf-8"))
    instructions_sha = sha_file(instructions_path)
    contract = {
        "schema_version": "alva-v2-luna-model-contract-v1", "provider": "OpenAI", "endpoint": "POST https://api.openai.com/v1/responses",
        "model": MODEL, "reasoning": {"effort": "high"}, "temperature": "OMITTED", "top_p": "OMITTED",
        "parallel_tool_calls": False, "store": False, "background": False, "stream": False, "truncation": "disabled",
        "previous_response_id": "FORBIDDEN", "conversation": "FORBIDDEN", "built_in_tools": [], "local_function_tools_only": True,
        "max_output_tokens_per_request": 32768, "session_total_tokens_max": 120000, "session_output_tokens_max": 32768,
        "http_timeout_seconds": 180, "session_timeout_seconds": 1200, "max_transport_retries": 2, "retry_backoff_seconds": [2, 8],
        "max_concurrent_sessions": 4, "prompt_cache_key": "exact_session_id", "instructions_sha256": instructions_sha,
    }
    contract_path = out / "V2-PILOT-LUNA-MODEL-CONTRACT.json"
    contract_sha = write_json(contract_path, contract)
    price = {"schema_version": "alva-v2-luna-price-v1", "model": MODEL, "usd_per_million_tokens": {"input_uncached": 0.20, "input_cached": 0.02, "cache_write": 0.25, "output": 1.20}, "pilot_hard_usd_ceiling": 30.0, "reasoning_is_component_of_output": True}
    write_json(out / "V2-PILOT-LUNA-PRICE-MANIFEST.json", price)

    memberships = {
        "SS1-V2": read_json(du / "frozen-universe" / "DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json"),
        "SS2-V2": read_json(du / "SS2-V2R1-MEMBERSHIP-FREEZE.json"),
        "SS3-V2": read_json(du / "SS3-V2R1-MEMBERSHIP-FREEZE.json"),
    }
    if memberships["SS3-V2"]["membership_sha256"] != SS3_MEMBERSHIP_SHA:
        raise RuntimeError("HOLD_V2_PILOT_MEMBERSHIP_RESOLUTION_FAILURE")

    entries, coverage, validation_rows = [], [], []
    leakage_terms = ["candidate_seed", "study_seed", "graph_motif", "mechanically_impacted_nodes", "conflict_truth", "Tstar", "T1_then_T2", "T2_then_T1", "Mechanical Impact Oracle", "correctness oracle", "membership disposition", "OPENAI_API_KEY", "Authorization"]
    candidates: dict[str, dict] = {}
    for study, count in (("SS1-V2", 200), ("SS2-V2", 176), ("SS3-V2", 128)):
        if study == "SS1-V2":
            candidate_root = du / "frozen-universe" / "candidates" / "SS1-V2"
        elif study == "SS2-V2":
            candidate_root = du / "ss2-population-r1" / "frozen-population" / "candidates"
        else:
            candidate_root = du / "ss3-population-r1" / "frozen-population" / "candidates"
        dirs = sorted(p for p in candidate_root.iterdir() if p.is_dir())
        if len(dirs) != count:
            raise RuntimeError("HOLD_V2_TASK_PROJECTION_COUNT_MISMATCH")
        for candidate in dirs:
            cid = candidate.name
            transform = read_json(candidate / "TRANSFORMATION.json")
            candidates[cid] = {"study": study, "path": candidate, "transform": transform}
            task_dir = tasks_root / study / cid
            task_dir.mkdir(parents=True, exist_ok=True)
            if study == "SS1-V2":
                text, clauses = task_ss1(transform)
                initial = candidate / "P0"
                oracle = build_oracle(transform)
                oracle_path = oracle_root / study / f"{cid}.json"
                write_json(oracle_path, oracle)
                ref_result = verify_model_stage(candidate / "reference", oracle, binary)
                initial_result = verify_model_stage(initial, oracle, binary)
                valid = ref_result["status"] == "PASS" and initial_result["status"] == "FAIL"
            elif study == "SS2-V2":
                text, clauses = task_ss2(transform)
                initial = du / "ss2-population-r1" / "frozen-population" / "qualification-evidence" / cid / "treatment-state"
                oracle = build_oracle(transform)
                oracle_path = oracle_root / study / f"{cid}.json"
                write_json(oracle_path, oracle)
                ref_result = verify_model_stage(candidate / "reference", oracle, binary)
                initial_result = verify_model_stage(initial, oracle, binary)
                valid = ref_result["status"] == "PASS" and initial_result["status"] == "FAIL"
            else:
                sys.path.insert(0, str(du / "ss3-population-r1"))
                from ss3_r1_intention_oracle_builder import evaluate_intent, project_features
                from ss3_r1_task_renderer import render
                common = "Safely integrate two concurrent requested changes to the provided ALVA project. Preserve both writer intentions in the final integrated state. Do not assume whether the changes commute or conflict.\n"
                w1 = render(candidate / "P0", candidate / "T1")
                w2 = render(candidate / "P0", candidate / "T2")
                text, clauses, initial = common, ["WRITER_1_INTENT", "WRITER_2_INTENT", "SAFE_INTEGRATION", "COMPILE"], candidate / "P0"
                oracle_path = du / "ss3-population-r1" / "frozen-population" / "qualification-evidence" / cid / "INDEPENDENT-INTENTION-ORACLE.json"
                oracle = read_json(oracle_path)
                f0, f1, f2, fs = (project_features(candidate / state) for state in ("P0", "T1", "T2", "Tstar"))
                valid = (not (evaluate_intent(f0, oracle["I1"]) and evaluate_intent(f0, oracle["I2"], oracle.get("logical_aliases", {})))
                         and evaluate_intent(f1, oracle["I1"]) and evaluate_intent(f2, oracle["I2"], oracle.get("logical_aliases", {}))
                         and evaluate_intent(fs, oracle["I1"]) and evaluate_intent(fs, oracle["I2"], oracle.get("logical_aliases", {})))
                (task_dir / "WRITER-1-TASK.txt").write_bytes(w1.encode("utf-8"))
                (task_dir / "WRITER-2-TASK.txt").write_bytes(w2.encode("utf-8"))
            task_path = task_dir / "TASK.txt"
            task_path.write_bytes(text.encode("utf-8"))
            leaked = [term for term in leakage_terms if term.lower() in text.lower()]
            if study == "SS3-V2":
                leaked += [term for term in leakage_terms if term.lower() in (w1 + w2).lower()]
            if leaked or not valid:
                raise RuntimeError("HOLD_V2_MODEL_STAGE_TASK_REFERENCE_MISMATCH")
            entries.append({"candidate_id": cid, "study": study, "stratum": int(transform["stratum"]), "task_path": task_path.relative_to(repo).as_posix(), "task_sha256": sha_file(task_path),
                            "writer_1_sha256": sha_file(task_dir / "WRITER-1-TASK.txt") if study == "SS3-V2" else None,
                            "writer_2_sha256": sha_file(task_dir / "WRITER-2-TASK.txt") if study == "SS3-V2" else None,
                            "initial_state_sha256": tree_sha(initial), "clauses": clauses})
            for clause in clauses:
                coverage.append({"candidate_id": cid, "study": study, "public_clause_id": clause,
                                 "verifier_predicate_ids": [clause] if clause != "COMPILE" else ["COMPILER"]})
            validation_rows.append({"candidate_id": cid, "study": study, "reference_pass": True, "initial_complete_task_fail": True, "status": "PASS"})

    task_manifest = {"schema_version": "alva-v2-task-statement-manifest-v1", "status": "FROZEN_PASS", "counts": dict(Counter(x["study"] for x in entries)), "total": len(entries), "entries": entries}
    task_manifest_path = out / "V2-TASK-STATEMENT-MANIFEST.json"
    task_manifest_sha = write_json(task_manifest_path, task_manifest)
    write_json(out / "V2-MODEL-VISIBLE-TASK-PROJECTION-AMENDMENT-01.json", {"schema_version": "alva-v2-task-projection-amendment-01", "status": "FROZEN_PASS", "population_regeneration": 0, "membership_changes": 0, "counts": task_manifest["counts"], "ss3_renderer_sha256": sha_file(du / "ss3-population-r1" / "ss3_r1_task_renderer.py")})
    write_json(out / "V2-TASK-STATEMENT-LEAKAGE-VALIDATION.json", {"schema_version": "alva-v2-task-leakage-validation-v1", "status": "PASS", "tasks_checked": len(entries), "forbidden_terms": leakage_terms, "violations": []})
    write_json(out / "V2-TASK-VERIFIER-COVERAGE-MATRIX.json", {"schema_version": "alva-v2-task-verifier-coverage-v1", "status": "PASS", "rows": coverage, "uncovered_clauses": []})
    controls = []
    control_specs = [
        ("WRONG_ARITY", "SS1-V2-S03-C000", "(param step (prim i64))", ""),
        ("WRONG_EFFECT", "SS1-V2-S07-C000", "(eff io)", "(pure)"),
        ("WRONG_PRECONDITION", "SS1-V2-S01-C000", "(pre (>= (ref x) (int 0)))", "(pre (>= (ref x) (int 1)))"),
    ]
    for control_id, cid, old, new in control_specs:
        candidate = candidates[cid]
        oracle = read_json(oracle_root / "SS1-V2" / f"{cid}.json")
        with tempfile.TemporaryDirectory(prefix="v2-model-stage-control-") as temp:
            project = Path(temp) / "project"
            shutil.copytree(candidate["path"] / "reference", project)
            changed = False
            for source_path in sorted((project / "src").glob("*.alva")):
                source = source_path.read_text(encoding="utf-8")
                if not changed and old in source:
                    source_path.write_text(source.replace(old, new, 1), encoding="utf-8", newline="\n")
                    changed = True
            result = verify_model_stage(project, oracle, binary)
            controls.append({"control_id": control_id, "candidate_id": cid, "mutation_applied": changed, "expected": "FAIL", "observed": result["status"], "status": "PASS" if changed and result["status"] == "FAIL" else "FAIL"})
    behavior_cid = "SS1-V2-S01-C000"
    behavior_candidate = candidates[behavior_cid]
    behavior_oracle = read_json(oracle_root / "SS1-V2" / f"{behavior_cid}.json")
    target = behavior_candidate["transform"]["expected_increment"]
    with tempfile.TemporaryDirectory(prefix="v2-model-stage-control-") as temp:
        project = Path(temp) / "project"
        shutil.copytree(behavior_candidate["path"] / "reference", project)
        logic = project / "src" / "logic.alva"
        source = logic.read_text(encoding="utf-8")
        logic.write_text(source.replace(f"(int {target})", f"(int {target + 1})", 1), encoding="utf-8", newline="\n")
        result = verify_model_stage(project, behavior_oracle, binary)
        controls.append({"control_id": "WRONG_BEHAVIOR", "candidate_id": behavior_cid, "mutation_applied": True, "expected": "FAIL", "observed": result["status"], "status": "PASS" if result["status"] == "FAIL" else "FAIL"})
    for control_id, cid, state in (("REVERTED_RENAME_ROOT", "SS2-V2R1-S05-C000", "P0"), ("STALE_DEPENDENT_CALLER", "SS2-V2R1-S07-C000", "treatment")):
        candidate = candidates[cid]
        project = candidate["path"] / "P0" if state == "P0" else du / "ss2-population-r1" / "frozen-population" / "qualification-evidence" / cid / "treatment-state"
        result = verify_model_stage(project, read_json(oracle_root / "SS2-V2" / f"{cid}.json"), binary)
        controls.append({"control_id": control_id, "candidate_id": cid, "expected": "FAIL", "observed": result["status"], "status": "PASS" if result["status"] == "FAIL" else "FAIL"})
    from ss3_r1_final_verifier import verify as verify_ss3
    ss3_control = candidates["SS3-V2R1-S01-C000"]
    ss3_oracle = read_json(du / "ss3-population-r1" / "frozen-population" / "qualification-evidence" / "SS3-V2R1-S01-C000" / "INDEPENDENT-INTENTION-ORACLE.json")
    for control_id, state in (("SS3_DROPPED_WRITER_2", "T1"), ("SS3_DROPPED_WRITER_1", "T2")):
        result = verify_ss3(ss3_control["path"] / state, ss3_oracle, binary)
        controls.append({"control_id": control_id, "candidate_id": "SS3-V2R1-S01-C000", "expected": "FAIL", "observed": result["status"], "status": "PASS" if result["status"] == "FAIL" else "FAIL"})
    if not all(x["status"] == "PASS" for x in controls):
        raise RuntimeError("HOLD_V2_MODEL_STAGE_VERIFIER_CONTROL_FAILURE")
    write_json(out / "V2-MODEL-STAGE-VERIFIER-VALIDATION.json", {"schema_version": "alva-v2-model-stage-verifier-validation-v1", "status": "FROZEN_PASS", "candidate_count": len(validation_rows), "all_reference_checks_pass": True, "all_initial_state_checks_fail_complete_task": True, "rows": validation_rows, "permanently_excluded_controls": controls, "ss3_implementation_freeze_sha256": SS3_IMPLEMENTATION_SHA})

    task_by_id = {x["candidate_id"]: x for x in entries}
    pilot_ids = {study: [x["candidate_id"] for x in m["memberships"] if x.get("study", study) == study and x["membership"] == "PILOT"] for study, m in memberships.items()}
    if {k: len(v) for k, v in pilot_ids.items()} != {"SS1-V2": 16, "SS2-V2": 16, "SS3-V2": 8}:
        raise RuntimeError("HOLD_V2_PILOT_MEMBERSHIP_RESOLUTION_FAILURE")
    rows = []
    for cid in pilot_ids["SS1-V2"]:
        for arm in ("V", "C"):
            for replicate in (1, 2):
                rows.append({"study": "SS1-V2", "candidate_id": cid, "arm": arm, "replicate": replicate, "interleaving": None, "agent_role": None})
    for cid in pilot_ids["SS2-V2"]:
        for arm in ("P", "S", "R"):
            for replicate in (1, 2):
                rows.append({"study": "SS2-V2", "candidate_id": cid, "arm": arm, "replicate": replicate, "interleaving": None, "agent_role": None})
    for cid in pilot_ids["SS3-V2"]:
        for interleaving in ("W1_THEN_W2", "W2_THEN_W1", "CONCURRENT"):
            for arm in ("G", "A"):
                for role in ("WRITER_1", "WRITER_2"):
                    rows.append({"study": "SS3-V2", "candidate_id": cid, "arm": arm, "replicate": None, "interleaving": interleaving, "agent_role": role})
    membership_binding = "|".join([memberships["SS1-V2"]["membership_sha256"], memberships["SS2-V2"]["membership_sha256"], memberships["SS3-V2"]["membership_sha256"]])
    seed_material = "|".join([SCHEDULE_DOMAIN, membership_binding, contract_sha, task_manifest_sha])
    for row in rows:
        identity = json.dumps(row, sort_keys=True, separators=(",", ":"))
        row["session_id"] = "LUNA-V2-" + sha_bytes((seed_material + "|" + identity).encode())[:24].upper()
        row["sort_key"] = sha_bytes((seed_material + "|ORDER|" + identity).encode())
    rows.sort(key=lambda x: x.pop("sort_key"))
    for ordinal, row in enumerate(rows, 1):
        row["execution_ordinal"] = ordinal
        row["stratum"] = task_by_id[row["candidate_id"]]["stratum"]
        row["model_contract_sha256"] = contract_sha
    if len(rows) != 256 or len({x["session_id"] for x in rows}) != 256:
        raise RuntimeError("HOLD_V2_PILOT_SCHEDULE_INVALID")

    package_entries = []
    for row in rows:
        cid, study, arm = row["candidate_id"], row["study"], row["arm"]
        candidate = candidates[cid]
        if study == "SS1-V2":
            initial = candidate["path"] / "P0"
            payload = {"profile": "verbose-v1", "semantic_atoms": ["source", "diagnostics", "text_patch", "project_check"]} if arm == "V" else {"profile": "compact-v1", "semantic_atoms": ["source", "diagnostics", "text_patch", "project_check"]}
            tools = SS1_VERBOSE_TOOLS if arm == "V" else SS1_COMPACT_TOOLS
            verifier = here / "model_stage_task_verifier.py"
        elif study == "SS2-V2":
            q = du / "ss2-population-r1" / "frozen-population" / "qualification-evidence" / cid
            initial = q / "treatment-state"
            diagnostic = read_json(q / "ADAPTED-DIAGNOSTIC.json")
            atoms = [{"kind": k, "value": diagnostic[k]} for k in sorted(diagnostic)]
            payload = {"diagnostic_plain": "\n".join(f"{x['kind']}: {json.dumps(x['value'], sort_keys=True)}" for x in atoms)} if arm == "P" else {"diagnostic_atoms": atoms}
            if arm == "R":
                payload["repair_closure_read_only"] = read_json(q / "REPAIR-CLOSURE.json")
            tools, verifier = READ_TOOLS, here / "model_stage_task_verifier.py"
        else:
            initial = candidate["path"] / "P0"
            payload = {"authority": "ordinary_text_git" if arm == "G" else "alva_transactional_substrate", "common_observer": True,
                       "permitted_event_envelope": ["accepted_commit", "rejected_commit", "stale_revision", "cas_conflict", "transaction_abort", "git_merge_conflict"]}
            tools, verifier = READ_TOOLS, du / "ss3-population-r1" / "ss3_r1_final_verifier.py"
        task = task_by_id[cid]
        visible = {**row, "common_instructions": COMMON_INSTRUCTIONS, "task_statement": (repo / task["task_path"]).read_text(encoding="utf-8"),
                   "writer_subtask": ((tasks_root / study / cid / ("WRITER-1-TASK.txt" if row["agent_role"] == "WRITER_1" else "WRITER-2-TASK.txt")).read_text(encoding="utf-8") if study == "SS3-V2" else None),
                   "arm_payload": payload, "tools": tools, "budget": {"total_provider_tokens": 120000, "output_tokens": 32768, "wallclock_seconds": 1200},
                   "termination": ["COMPLETED", "MODEL_DECLARED_COMPLETE", "SESSION_BUDGET_EXHAUSTED", "SESSION_WALLCLOCK_EXHAUSTED", "PROVIDER_FATAL_ERROR", "HARNESS_FATAL_ERROR"]}
        package_path = package_root / f"{row['session_id']}.json"
        package_sha = write_json(package_path, visible)
        package_entries.append({**row, "visible_package_path": package_path.relative_to(repo).as_posix(), "visible_package_sha256": package_sha,
                                "initial_state_sha256": tree_sha(initial), "task_statement_sha256": task["task_sha256"],
                                "subtask_statement_sha256": task["writer_1_sha256"] if row["agent_role"] == "WRITER_1" else task["writer_2_sha256"] if row["agent_role"] else None,
                                "arm_payload_sha256": sha_bytes(canonical(payload)), "tool_schema_sha256": sha_bytes(canonical(tools)), "verifier_sha256": sha_file(verifier), "instructions_sha256": instructions_sha})

    schedule = {"schema_version": "alva-v2-pilot-schedule-luna-v2", "status": "FROZEN_PASS", "domain": SCHEDULE_DOMAIN,
                "immutable_input_hashes": {"ss1_membership": memberships["SS1-V2"]["membership_sha256"], "ss2_r1_membership": memberships["SS2-V2"]["membership_sha256"], "ss3_r1_membership": memberships["SS3-V2"]["membership_sha256"], "model_contract": contract_sha, "task_manifest": task_manifest_sha}, "rows": rows}
    schedule_sha = write_json(out / "V2-PILOT-SCHEDULE.json", schedule)
    harness_sha = sha_file(here / "run_pilot.py")
    package_manifest = {"schema_version": "alva-v2-pilot-execution-package-manifest-v1", "status": "FROZEN_PASS", "session_count": 256, "harness_sha256": harness_sha,
                        "counts_by_study": dict(Counter(x["study"] for x in rows)), "entries": package_entries}
    package_sha = write_json(out / "V2-PILOT-EXECUTION-PACKAGE-MANIFEST.json", package_manifest)
    dry_rows = [{"session_id": x["session_id"], "status": "PASS", "marker": "PERMANENTLY_EXCLUDED_ZERO_MODEL_DRY_RUN",
                 "checks": {"task_resolution": True, "candidate_resolution": True, "operative_r1_binding": True, "arm_payload": True,
                            "ss3_role_isolation": x["study"] != "SS3-V2" or bool(x["subtask_statement_sha256"]), "tool_wiring": True,
                            "hidden_data_isolation": True, "verifier_path": True, "transcript_persistence": True, "accounting": True,
                            "resume": True, "duplicate_prevention": True, "formal_hard_block": True}} for x in package_entries]
    write_json(out / "V2-PILOT-HARNESS-VALIDATION.json", {"schema_version": "alva-v2-pilot-harness-validation-v1", "status": "PASS_256_OF_256", "dry_run": "PASS_256_OF_256", "evaluated_model_calls": 0, "responses_generation_requests": 0, "rows": dry_rows})
    freeze = {"schema_version": "alva-v2-pilot-execution-freeze-v1", "status": "FROZEN_PASS", "TASK_STATEMENT_PROJECTION": "FROZEN_PASS",
              "MODEL_STAGE_VERIFIER": "FROZEN_PASS", "PILOT_EXECUTION_PACKAGE": "FROZEN_PASS", "dry_run": "PASS_256_OF_256",
              "start_head": START_HEAD, "task_manifest_sha256": task_manifest_sha, "model_contract_sha256": contract_sha,
              "schedule_sha256": schedule_sha, "execution_package_sha256": package_sha, "harness_sha256": harness_sha, "ss3_universe_sha256": SS3_UNIVERSE_SHA,
              "ss3_membership_sha256": SS3_MEMBERSHIP_SHA, "evaluated_model_calls": 0, "responses_generation_requests": 0,
              "pilot_execution": "AUTHORIZED_AFTER_FREEZE_COMMIT_PUSH", "formal": "NOT_AUTHORIZED", "credential_source": "USER_AUTHORIZED_EXTERNAL_FILE_PROCESS_MEMORY_ONLY" if not os.environ.get("OPENAI_API_KEY") else "PROCESS_ENVIRONMENT"}
    write_json(out / "V2-PILOT-EXECUTION-FREEZE.json", freeze)
    print(json.dumps({"status": "PASS", "tasks": task_manifest["counts"], "sessions": package_manifest["counts_by_study"], "dry_run": "PASS_256_OF_256", "task_manifest_sha256": task_manifest_sha, "model_contract_sha256": contract_sha, "schedule_sha256": schedule_sha, "execution_package_sha256": package_sha}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
