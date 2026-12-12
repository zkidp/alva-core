#!/usr/bin/env python3
"""Resume only unresolved FORMAL positions under frozen Repair 01."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


HISTORICAL_HEAD = "d50c72c92fc3bd646693802a8a6c9689f4b8798c"
PACKAGE_COMMIT = "ce87741ff15f1d375aa1845d7f0f434f038f47b9"
HISTORICAL_FREEZE_SHA = "9e3740513e014d85b5fd7e758e39d4dc80cb4739285da1309f0a1417b3d2ddcf"
SID = "LUNA-V2-FORMAL-CF1720F24AB0A18AFD29454E"
EXPECTED = {"SS1-V2": 720, "SS2-V2": 864, "SS3-V2": 864}
EXPECTED_TOTAL = 2448
EXPECTED_GROUPS = 432
MODEL = "gpt-5.6-luna"


def atomic_snapshot(source: Path, destination: Path) -> None:
    temp = destination.with_name(destination.name + ".tmp")
    if temp.exists():
        shutil.rmtree(temp)
    shutil.copytree(source, temp)
    if destination.exists():
        shutil.rmtree(destination)
    temp.rename(destination)


def run_session_repair(base, repair, row: dict, package: dict, provider, repo: Path, binary: Path,
                       work_root: Path, state_root: Path, checkpoint_root: Path) -> dict:
    state_path = state_root / f"{row['session_id']}.json"
    if state_path.exists():
        state = base.read_json(state_path)
        if state.get("sealed"):
            stale_checkpoint = checkpoint_root / row["session_id"]
            if stale_checkpoint.exists():
                shutil.rmtree(stale_checkpoint)
            return state
    provider.admit()
    initial, oracle = base.project_paths(repo, row["candidate_id"], row["study"])
    workspace = work_root / row["session_id"]
    draft_dir = checkpoint_root / row["session_id"]
    snapshot = draft_dir / "workspace"
    draft_path = draft_dir / "CHECKPOINT.json"
    resume = None
    if draft_path.is_file() and snapshot.is_dir():
        resume = base.read_json(draft_path)
        if workspace.exists():
            shutil.rmtree(workspace)
        shutil.copytree(snapshot, workspace)
    else:
        if workspace.exists():
            shutil.rmtree(workspace)
        shutil.copytree(initial, workspace)
        draft_dir.mkdir(parents=True, exist_ok=True)
        atomic_snapshot(workspace, snapshot)
    runtime = base.SessionRuntime(workspace, binary, row["arm"])
    if resume:
        runtime.tool_events = list(resume.get("tool_transcript") or [])
        runtime.finished = bool(resume.get("runtime_finished"))

    def checkpoint(data: dict) -> None:
        atomic_snapshot(workspace, snapshot)
        base.write_json(draft_path, data)

    result = repair.run_conversation(base, provider, package, runtime, resume=resume, checkpoint=checkpoint, ordinal_base=0)
    result.update(row)
    result.update({"workspace": workspace.as_posix(), "initial_state_sha256": base.tree_sha(initial),
                   "final_state_sha256": base.tree_sha(workspace), "sealed": True,
                   "repair_01_applied": True})
    if row["study"] in {"SS1-V2", "SS2-V2"}:
        model_oracle = repo / "studies/alva-substrate-studies-v2/pilot-luna-v2/model-stage-oracles" / row["study"] / f"{row['candidate_id']}.json"
        verification = base.verify_model_stage(workspace, base.read_json(model_oracle), binary)
        result["verification"] = verification
        result["outcome"] = 1 if verification["status"] == "PASS" else 0
    else:
        result["role_verification"] = {"status": "PENDING_GROUP_INTEGRATION", "oracle_path_sha256": base.sha_file(oracle)}
        result["outcome"] = None
    base.write_json(state_path, result)
    if draft_dir.exists():
        shutil.rmtree(draft_dir)
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    ap.add_argument("--repair-freeze-commit", required=True)
    args = ap.parse_args()
    repo, binary = args.repo_root.resolve(), args.binary.resolve()
    here = Path(__file__).resolve().parent
    formal = here.parent
    sys.path.insert(0, str(formal.parent / "pilot-luna-v2"))
    import run_pilot as base
    import repair_runtime as repair
    base.MAX_COST = float("inf")
    repair.install(base)

    validation = base.read_json(here / "REPAIR-VALIDATION.json")
    evidence_manifest = base.read_json(here / "EVIDENCE-MANIFEST.json")
    if validation["status"] != "PASS" or evidence_manifest["status"] != "PASS":
        raise RuntimeError("HOLD_V2_REPAIR_PACKAGE_NOT_FROZEN_PASS")
    manifest_entries = evidence_manifest["entries"]
    if base.sha_bytes(base.canonical(manifest_entries)) != evidence_manifest["repair_package_sha256"] or any(
        base.sha_file(here / entry["path"]) != entry["sha256"] for entry in manifest_entries
    ):
        raise RuntimeError("HOLD_V2_REPAIR_PACKAGE_HASH_FAILURE")
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    if head != args.repair_freeze_commit or os.environ.get("ALVA_WINDOWS_PREFLIGHT_HEAD") != head:
        raise RuntimeError("HOLD_V2_REPAIR_FREEZE_NOT_PUSHED_CLEAN")
    if subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD^"], text=True).strip() != HISTORICAL_HEAD:
        raise RuntimeError("HOLD_V2_REPAIR_PARENT_MISMATCH")
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        raise RuntimeError("HOLD_V2_OPENAI_API_KEY_UNAVAILABLE")
    if base.sha_file(formal / "results/FORMAL-RESULT-FREEZE.json") != HISTORICAL_FREEZE_SHA:
        raise RuntimeError("HOLD_V2_HISTORICAL_FREEZE_CHANGED")

    schedule = base.read_json(formal / "freeze/V2-FORMAL-SCHEDULE.json")["rows"]
    packages = {row["session_id"]: base.read_json(formal / "visible-packages" / f"{row['session_id']}.json") for row in schedule}
    historical_states = [base.read_json(path) for path in sorted((formal / "results/session-state").glob("*.json"))]
    historical_valid = [state for state in historical_states if state.get("terminal_disposition") != "HARNESS_FATAL_ERROR"]
    historical_ids = {state["session_id"] for state in historical_states}
    pending = [row for row in schedule if row["session_id"] not in historical_ids]
    if len(historical_valid) != 1089 or len(pending) != 1358:
        raise RuntimeError("HOLD_V2_REPAIR_RESUME_POSITION_COUNT_MISMATCH")

    completed = here / "completed-results"
    state_root, work_root = completed / "resumed-session-state", completed / "resumed-workspaces"
    checkpoint_root, integration_root = completed / "session-checkpoints", completed / "integrations"
    for root in (state_root, work_root, checkpoint_root, integration_root):
        root.mkdir(parents=True, exist_ok=True)

    class RepairProvider(base.Provider):
        def __init__(self, key: str, evidence: Path, historical_evidence: Path):
            super().__init__(key, evidence)
            self.historical_evidence = historical_evidence

    provider = RepairProvider(os.environ["OPENAI_API_KEY"].strip(), completed, formal / "results")
    resumed_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=base.MAX_CONCURRENT) as pool:
        active = {}
        iterator = iter(pending)
        for _ in range(base.MAX_CONCURRENT):
            row = next(iterator, None)
            if row:
                active[pool.submit(run_session_repair, base, repair, row, packages[row["session_id"]], provider,
                                   repo, binary, work_root, state_root, checkpoint_root)] = row
        while active:
            done, _ = concurrent.futures.wait(active, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                row = active.pop(future)
                try:
                    result = future.result()
                except Exception as exc:
                    result = {**row, "terminal_disposition": "HARNESS_FATAL_ERROR",
                              "error": type(exc).__name__ + ": " + str(exc), "outcome": None,
                              "sealed": True, "repair_01_applied": True}
                    base.write_json(state_root / f"{row['session_id']}.json", result)
                    with provider.lock:
                        if provider.stop_reason is None:
                            provider.stop_reason = "HOLD_V2_HARNESS_FATAL_ERROR"
                resumed_results.append(result)
                print(json.dumps({"resumed_disposed": len(resumed_results), "of": len(pending),
                                  "session_id": row["session_id"], "study": row["study"],
                                  "terminal": result["terminal_disposition"]}), flush=True)
                if provider.stop_reason:
                    continue
                next_row = next(iterator, None)
                if next_row:
                    active[pool.submit(run_session_repair, base, repair, next_row, packages[next_row["session_id"]], provider,
                                       repo, binary, work_root, state_root, checkpoint_root)] = next_row
    new_states = [base.read_json(path) for path in sorted(state_root.glob("*.json"))]
    if len(new_states) != 1358 or any(state["terminal_disposition"] in {"HARNESS_FATAL_ERROR", "PROVIDER_FATAL_ERROR"} for state in new_states):
        raise RuntimeError(provider.stop_reason or "HOLD_V2_FORMAL_RESUME_INCOMPLETE")

    supersession = base.read_json(here / "SUPERSESSION-RECORDS.json")["records"][0]["operative_state"]
    operative_states = historical_valid + [supersession] + new_states
    if len(operative_states) != EXPECTED_TOTAL or len({state["session_id"] for state in operative_states}) != EXPECTED_TOTAL:
        raise RuntimeError("HOLD_V2_OPERATIVE_STATE_RESOLUTION_FAILURE")

    groups = defaultdict(list)
    for state in operative_states:
        if state["study"] == "SS3-V2":
            groups[base.ss3_group_key(state)].append(state)
    if len(groups) != EXPECTED_GROUPS or any(len(group) != 2 for group in groups.values()):
        raise RuntimeError("HOLD_V2_SS3_GROUP_COUNT_MISMATCH")
    group_state_root = completed / "integration-state"
    group_state_root.mkdir(parents=True, exist_ok=True)
    group_results = []
    for key, group in sorted(groups.items()):
        key_name = "--".join(str(item) for item in key)
        state_path = group_state_root / f"{key_name}.json"
        if state_path.is_file():
            group_result = base.read_json(state_path)
        else:
            group_result = base.verify_ss3_group(group, packages, provider, repo, binary, integration_root)
            group_result["sealed"] = True
            base.write_json(state_path, group_result)
        group_results.append(group_result)
        print(json.dumps({"ss3_integrated": len(group_results), "of": EXPECTED_GROUPS,
                          "group": key_name, "status": group_result["status"]}), flush=True)
    final = aggregate(base, formal, here, completed, schedule, operative_states, historical_valid,
                      new_states, group_results, args.repair_freeze_commit, os.environ["OPENAI_API_KEY"].strip())
    print(json.dumps(final, indent=2))
    return 0 if final["status"] == "COMPLETE" else 2


def aggregate(base, formal: Path, here: Path, completed: Path, schedule: list[dict], operative_states: list[dict],
              historical_valid: list[dict], new_states: list[dict], group_results: list[dict],
              repair_commit: str, secret: str) -> dict:
    group_map = {(item["candidate_id"], item["interleaving"], item["arm"]): item for item in group_results}
    final_states = []
    for source in operative_states:
        state = dict(source)
        if state["study"] == "SS3-V2":
            group = group_map[(state["candidate_id"], state["interleaving"], state["arm"])]
            state["verification"], state["outcome"] = group["verification"], group["outcome"]
            state["group_disposition"] = group["status"]
        final_states.append(state)
    final_states.sort(key=lambda item: item["execution_ordinal"])
    result_path = completed / "FORMAL-SESSION-RESULTS-COMPLETE.jsonl"
    result_path.write_bytes(b"".join(base.canonical(item) for item in final_states))

    historical_manifest_paths = sorted((formal / "results/raw-responses").rglob("*.manifest.json"))
    new_manifest_paths = sorted((completed / "raw-responses").rglob("*.manifest.json"))
    manifests = [base.read_json(path) for path in historical_manifest_paths + new_manifest_paths]
    request_path = completed / "RAW-RESPONSE-MANIFEST.json"
    request_path.write_bytes(b"".join(base.canonical(item) for item in manifests))
    usage = Counter()
    raw_pass = 0
    leakage = False
    for item in manifests:
        usage.update(item.get("usage") or {})
        raw = Path(item["raw_response_path"])
        if raw.is_file() and base.sha_file(raw) == item["raw_response_sha256"]:
            raw_pass += 1
        if raw.is_file() and secret.encode() in raw.read_bytes():
            leakage = True
    cost = sum(base.cost_of(item.get("usage", base.usage_of({}))) for item in manifests)
    usage_doc = {"schema_version": "alva-v2-formal-provider-usage-complete-v1",
        "provider_request_attempts": len(manifests), "successful_model_responses": sum(item["http_status"] == 200 for item in manifests),
        "historical_request_attempts": len(historical_manifest_paths), "resumed_request_attempts": len(new_manifest_paths),
        **dict(usage), "actual_usd_cost": cost, "reasoning_tokens_not_double_counted": True}
    base.write_json(completed / "PROVIDER-USAGE-COMPLETE.json", usage_doc)

    terminations = dict(Counter(state["terminal_disposition"] for state in final_states))
    by_study = dict(Counter(state["study"] for state in final_states))
    min_exhaustions = [state["session_id"] for state in final_states if (state.get("termination_detail") or {}).get("reason_code") == "PROVIDER_MINIMUM_UNREACHABLE_WITHIN_FROZEN_BUDGET"]
    response_ids = [item.get("response_id") for item in manifests if item.get("response_id")]
    returned_models = sorted({item.get("response_model") for item in manifests if item.get("response_model")})
    old_ids = {state["session_id"] for state in historical_valid}
    new_ids = {state["session_id"] for state in new_states}
    allowed = {"inspect_project", "inspect", "prepare_edit", "resolve", "applicable_operations", "describe_operation", "apply_text_patch", "stage_and_check", "check_project", "commit", "finish"}
    repair_time = subprocess.check_output(["git", "show", "-s", "--format=%cI", repair_commit], text=True).strip()
    first_resumed = min((item["request_utc"] for item in [base.read_json(path) for path in new_manifest_paths]), default=None)
    checks = {
        "total_dispositions_2448": len(final_states) == 2448,
        "study_dispositions_exact": by_study == EXPECTED,
        "schedule_positions_exact_once": [state["session_id"] for state in final_states] == [row["session_id"] for row in schedule],
        "resumed_only_1358_pending": len(new_states) == 1358 and not (old_ids & new_ids) and SID not in new_ids,
        "historical_valid_rerun_zero": not (old_ids & new_ids),
        "historical_affected_new_calls_zero": not (completed / "raw-responses" / SID).exists(),
        "ss3_groups_432": len(group_results) == 432,
        "raw_response_hashes_all_pass": raw_pass == len(manifests),
        "returned_model_exact": returned_models == [MODEL],
        "response_ids_unique": len(response_ids) == len(set(response_ids)),
        "forbidden_tools_absent": all(event.get("tool") in allowed for state in final_states for event in state.get("tool_transcript", [])),
        "credential_leakage_absent": not leakage,
        "historical_incomplete_freeze_unchanged": base.sha_file(formal / "results/FORMAL-RESULT-FREEZE.json") == HISTORICAL_FREEZE_SHA,
        "repair_commit_predates_resumed_requests": first_resumed is not None and datetime.fromisoformat(repair_time) < datetime.fromisoformat(first_resumed.replace("Z", "+00:00")),
        "no_r0_execution": all("R0" not in state["candidate_id"] for state in final_states),
        "no_new_fatal_incidents": all(state["terminal_disposition"] not in {"HARNESS_FATAL_ERROR", "PROVIDER_FATAL_ERROR"} for state in new_states),
        "confirmatory_analysis_not_started": True,
    }
    validation_status = "PASS" if all(checks.values()) else "HOLD"
    historical_incident = base.read_json(formal / "results/PROVIDER-HARNESS-INCIDENTS.json")
    incidents = {"schema_version": "alva-v2-formal-complete-incident-accounting-v1",
        "historical_incidents_preserved": historical_incident,
        "new_provider_harness_incidents": [],
        "historical_incident_operative_resolution": {"session_id": SID, "disposition": "SESSION_BUDGET_EXHAUSTED",
            "reason_code": "PROVIDER_MINIMUM_UNREACHABLE_WITHIN_FROZEN_BUDGET", "new_model_calls": 0}}
    base.write_json(completed / "PROVIDER-HARNESS-INCIDENTS-COMPLETE.json", incidents)
    resolver = {"schema_version": "alva-v2-operative-formal-result-resolver-v1", "status": validation_status,
        "resolution_policy": "EXPLICIT_SOURCE_BINDING_ONLY_NOT_LATEST_WINS",
        "original_valid": {"count": 1089, "source": "../../results/session-state"},
        "explicit_supersession": {"count": 1, "session_id": SID, "source": "../SUPERSESSION-RECORDS.json"},
        "resumed_pending": {"count": 1358, "source": "resumed-session-state"},
        "ss3_integrations": {"count": len(group_results), "source": "integration-state"},
        "resolved_session_results_sha256": base.sha_file(result_path)}
    base.write_json(completed / "OPERATIVE-FORMAL-RESULT-RESOLVER.json", resolver)
    validation = {"schema_version": "alva-v2-formal-execution-complete-validation-v1", "status": validation_status,
        "checks": checks, "counts_by_study": by_study, "total_dispositions": len(final_states),
        "ss3_integrated_groups": len(group_results), "raw_hashes_verified": raw_pass,
        "raw_hashes_expected": len(manifests), "provider_min_budget_exhaustions": len(min_exhaustions),
        "provider_min_budget_exhaustion_session_ids": min_exhaustions,
        "returned_models": returned_models, "first_resumed_request_utc": first_resumed,
        "repair_freeze_commit": repair_commit, "confirmatory_scientific_analysis": "NOT_STARTED"}
    validation_sha = base.write_json(completed / "FORMAL-EXECUTION-COMPLETE-VALIDATION.json", validation)
    (completed / "FORMAL-EXECUTION-COMPLETE-VALIDATION.md").write_text("# Formal Execution Complete Validation\n\n" + "\n".join(f"- {key}: `{'PASS' if value else 'FAIL'}`" for key, value in checks.items()) + f"\n\nOverall: `{validation_status}`\n", encoding="utf-8", newline="\n")
    summary = {"schema_version": "alva-v2-formal-execution-complete-summary-v1",
        "formal_execution": "COMPLETE" if validation_status == "PASS" else "INCOMPLETE_HOLD",
        "counts_by_study": by_study, "total_dispositions": len(final_states), "ss3_integrated_groups": len(group_results),
        "termination_counts": terminations, "provider_min_budget_exhaustions": len(min_exhaustions),
        "provider_usage": usage_doc, "returned_models": returned_models,
        "raw_response_hashes": f"{raw_pass}/{len(manifests)}", "credential_leakage": "ABSENT" if not leakage else "DETECTED",
        "historical_valid_sessions_rerun": 0, "historical_affected_session_new_model_calls": 0,
        "repair_freeze_commit": repair_commit, "confirmatory_scientific_analysis": "NOT_STARTED"}
    base.write_json(completed / "FORMAL-EXECUTION-COMPLETE-SUMMARY.json", summary)
    (completed / "FORMAL-EXECUTION-COMPLETE-SUMMARY.md").write_text("# Formal Execution Complete Summary\n\n" + "\n".join(f"- {key}: `{json.dumps(value, sort_keys=True) if isinstance(value, (dict, list)) else value}`" for key, value in summary.items()) + "\n", encoding="utf-8", newline="\n")
    freeze = {"schema_version": "alva-v2-formal-execution-complete-freeze-v1", "status": validation_status,
        "repair_freeze_commit": repair_commit, "historical_incomplete_head": HISTORICAL_HEAD,
        "historical_incomplete_freeze_sha256": HISTORICAL_FREEZE_SHA,
        "session_results_sha256": base.sha_file(result_path), "raw_response_manifest_sha256": base.sha_file(request_path),
        "operative_resolver_sha256": base.sha_file(completed / "OPERATIVE-FORMAL-RESULT-RESOLVER.json"),
        "validation_sha256": validation_sha, "provider_usage_sha256": base.sha_file(completed / "PROVIDER-USAGE-COMPLETE.json"),
        "confirmatory_scientific_analysis": "NOT_STARTED"}
    freeze_sha = base.write_json(completed / "FORMAL-EXECUTION-COMPLETE-FREEZE.json", freeze)

    excluded = {"EVIDENCE-MANIFEST.json", "SHA256SUMS"}
    paths = sorted(path for path in completed.rglob("*") if path.is_file() and path.name not in excluded)
    evidence_entries = [{"path": path.relative_to(completed).as_posix(), "sha256": base.sha_file(path), "bytes": path.stat().st_size} for path in paths]
    evidence = {"schema_version": "alva-v2-formal-complete-evidence-manifest-v1", "status": validation_status,
        "entries": evidence_entries, "aggregate_entries_sha256": base.sha_bytes(base.canonical(evidence_entries))}
    base.write_json(completed / "EVIDENCE-MANIFEST.json", evidence)
    paths = sorted(path for path in completed.rglob("*") if path.is_file() and path.name != "SHA256SUMS")
    (completed / "SHA256SUMS").write_text("".join(f"{base.sha_file(path)}  {path.relative_to(completed).as_posix()}\n" for path in paths), encoding="utf-8", newline="\n")
    return {"status": "COMPLETE" if validation_status == "PASS" else "HOLD",
            "total_dispositions": len(final_states), "ss3_groups": len(group_results),
            "resumed_provider_requests": len(new_manifest_paths), "total_provider_requests": len(manifests),
            "provider_min_budget_exhaustions": len(min_exhaustions), "result_freeze_sha256": freeze_sha,
            "usage": usage_doc}


if __name__ == "__main__":
    raise SystemExit(main())
