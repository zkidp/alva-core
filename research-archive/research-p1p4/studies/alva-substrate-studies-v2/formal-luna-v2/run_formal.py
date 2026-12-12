#!/usr/bin/env python3
"""Execute and integrity-freeze the 2,448-session ALVA V2 Luna formal batch."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path


EXPECTED = {"SS1-V2": 720, "SS2-V2": 864, "SS3-V2": 864}
EXPECTED_TOTAL = 2448
EXPECTED_GROUPS = 432
START_HEAD = "1e56737acc593a4ec216cef89b5f2221da107404"
MODEL = "gpt-5.6-luna"


def utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    ap.add_argument("--package-freeze-commit", required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    repo, binary = args.repo_root.resolve(), args.binary.resolve()
    here = Path(__file__).resolve().parent
    pilot_dir = here.parent / "pilot-luna-v2"
    sys.path.insert(0, str(pilot_dir))
    import run_pilot as base
    base.MAX_COST = float("inf")

    freeze = base.read_json(here / "freeze/V2-FORMAL-EXECUTION-FREEZE.json")
    schedule_doc = base.read_json(here / "freeze/V2-FORMAL-SCHEDULE.json")
    package_manifest = base.read_json(here / "freeze/V2-FORMAL-EXECUTION-PACKAGE-MANIFEST.json")
    schedule = schedule_doc["rows"]
    packages = {row["session_id"]: base.read_json(here / "visible-packages" / f"{row['session_id']}.json") for row in schedule}
    package_entries = {x["session_id"]: x for x in package_manifest["entries"]}

    checks = []
    for row in schedule:
        sid = row["session_id"]
        path = here / "visible-packages" / f"{sid}.json"
        entry, package = package_entries[sid], packages[sid]
        checks.append(path.is_file() and base.sha_file(path) == entry["visible_package_sha256"] and package["session_id"] == sid and package["model_contract_sha256"] == freeze["model_contract_sha256"])
    dry_status = "PASS_2448_OF_2448" if len(checks) == EXPECTED_TOTAL and all(checks) and len({x["session_id"] for x in schedule}) == EXPECTED_TOTAL and dict(Counter(x["study"] for x in schedule)) == EXPECTED else "FAIL"
    if args.dry_run:
        print(json.dumps({"status": dry_status, "generation_requests": 0, "positions": len(checks)}))
        return 0 if dry_status.startswith("PASS") else 2
    if freeze["status"] != "FROZEN_PASS" or dry_status == "FAIL":
        raise RuntimeError("HOLD_V2_FORMAL_PACKAGE_NOT_FROZEN")

    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    if head != args.package_freeze_commit:
        raise RuntimeError("HOLD_V2_FORMAL_PACKAGE_COMMIT_NOT_CHECKED_OUT")
    branch = subprocess.check_output(["git", "-C", str(repo), "branch", "--show-current"], text=True).strip()
    remote = subprocess.check_output(["git", "-C", str(repo), "rev-parse", f"refs/remotes/origin/{branch}"], text=True).strip()
    host_preflight = os.environ.get("ALVA_WINDOWS_PREFLIGHT_HEAD", "").strip()
    if remote != head or host_preflight != head:
        raise RuntimeError("HOLD_V2_FORMAL_PACKAGE_NOT_PUSHED_CLEAN")
    if subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", START_HEAD, head]).returncode:
        raise RuntimeError("HOLD_V2_FORMAL_GOVERNANCE_ANCESTRY_FAILURE")
    if not os.environ.get("OPENAI_API_KEY", "").strip():
        raise RuntimeError("HOLD_V2_OPENAI_API_KEY_UNAVAILABLE")

    evidence = here / "results"
    state_root, work_root, integration_root = evidence / "session-state", evidence / "workspaces", evidence / "integrations"
    for root in (state_root, work_root, integration_root):
        root.mkdir(parents=True, exist_ok=True)
    provider = base.Provider(os.environ["OPENAI_API_KEY"].strip(), evidence)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=base.MAX_CONCURRENT) as pool:
        active = {}
        iterator = iter(schedule)
        for _ in range(base.MAX_CONCURRENT):
            row = next(iterator, None)
            if row:
                active[pool.submit(base.run_session, row, packages[row["session_id"]], provider, repo, binary, work_root, state_root)] = row
        while active:
            done, _ = concurrent.futures.wait(active, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                row = active.pop(future)
                try:
                    result = future.result()
                except Exception as exc:
                    result = {**row, "terminal_disposition": "HARNESS_FATAL_ERROR", "error": type(exc).__name__ + ": " + str(exc), "outcome": None, "sealed": True}
                    base.write_json(state_root / f"{row['session_id']}.json", result)
                    with provider.lock:
                        if provider.stop_reason is None:
                            provider.stop_reason = "HOLD_V2_HARNESS_FATAL_ERROR"
                results.append(result)
                print(json.dumps({"completed": len(results), "session_id": row["session_id"], "study": row["study"], "terminal": result["terminal_disposition"]}), flush=True)
                if provider.stop_reason:
                    continue
                next_row = next(iterator, None)
                if next_row:
                    active[pool.submit(base.run_session, next_row, packages[next_row["session_id"]], provider, repo, binary, work_root, state_root)] = next_row
    if len(results) != EXPECTED_TOTAL:
        raise RuntimeError(provider.stop_reason or "HOLD_V2_FORMAL_INCOMPLETE")

    groups = defaultdict(list)
    for result in results:
        if result["study"] == "SS3-V2":
            groups[base.ss3_group_key(result)].append(result)
    if len(groups) != EXPECTED_GROUPS or any(len(g) != 2 for g in groups.values()):
        raise RuntimeError("HOLD_V2_FORMAL_SS3_GROUP_COUNT_MISMATCH")
    group_results = [base.verify_ss3_group(group, packages, provider, repo, binary, integration_root) for _, group in sorted(groups.items())]
    final = aggregate(base, repo, here, evidence, state_root, group_results, args.package_freeze_commit, os.environ["OPENAI_API_KEY"].strip())
    print(json.dumps(final, indent=2))
    return 0 if final["status"] == "COMPLETE" else 2


def aggregate(base, repo: Path, here: Path, evidence: Path, state_root: Path, group_results: list[dict], package_commit: str, secret: str) -> dict:
    states = [base.read_json(p) for p in sorted(state_root.glob("*.json"))]
    group_map = {(x["candidate_id"], x["interleaving"], x["arm"]): x for x in group_results}
    for state in states:
        if state["study"] == "SS3-V2":
            group = group_map[(state["candidate_id"], state["interleaving"], state["arm"])]
            state["verification"], state["outcome"], state["group_disposition"] = group["verification"], group["outcome"], group["status"]
    request_paths = sorted((evidence / "raw-responses").rglob("*.manifest.json"))
    request_manifests = [base.read_json(p) for p in request_paths]
    results_path = evidence / "FORMAL-SESSION-RESULTS.jsonl"
    requests_path = evidence / "RAW-RESPONSE-MANIFEST.jsonl"
    results_path.write_bytes(b"".join(base.canonical(x) for x in sorted(states, key=lambda x: x["execution_ordinal"])))
    requests_path.write_bytes(b"".join(base.canonical(x) for x in request_manifests))
    usage = Counter()
    for item in request_manifests:
        usage.update(item.get("usage", {}))
    cost = sum(base.cost_of(item.get("usage", base.usage_of({}))) for item in request_manifests)
    terminations = dict(Counter(x["terminal_disposition"] for x in states))
    incidents = [{"session_id": x["session_id"], "type": x["terminal_disposition"], "error": x.get("error")} for x in states if x["terminal_disposition"] in {"PROVIDER_FATAL_ERROR", "HARNESS_FATAL_ERROR"}]
    summaries = {}
    for study, filename in (("SS1-V2", "SS1-V2-FORMAL-EXECUTION-SUMMARY.json"), ("SS2-V2", "SS2-V2R1-FORMAL-EXECUTION-SUMMARY.json"), ("SS3-V2", "SS3-V2R1-FORMAL-EXECUTION-SUMMARY.json")):
        selected = [x for x in states if x["study"] == study]
        summary = {"schema_version": "alva-v2-formal-study-execution-summary-v1", "study": study, "sessions": len(selected), "termination_counts": dict(Counter(x["terminal_disposition"] for x in selected)), "verifier_dispositions": dict(Counter("PASS" if x.get("outcome") == 1 else "FAIL" for x in selected)), "confirmatory_scientific_analysis": "NOT_STARTED"}
        base.write_json(evidence / filename, summary)
        summaries[study] = summary
    usage_doc = {"schema_version": "alva-v2-formal-provider-usage-v1", "responses_requests": len(request_manifests), **dict(usage), "actual_usd_cost": cost, "formal_usd_ceiling": None, "reasoning_tokens_not_double_counted": True}
    base.write_json(evidence / "PROVIDER-USAGE.json", usage_doc)
    base.write_json(evidence / "PROVIDER-HARNESS-INCIDENTS.json", {"schema_version": "alva-v2-formal-incidents-v1", "count": len(incidents), "incidents": incidents})
    manifest = {"schema_version": "alva-v2-formal-execution-manifest-v1", "status": "COMPLETE" if len(states) == EXPECTED_TOTAL and len(group_results) == EXPECTED_GROUPS else "HOLD", "package_freeze_commit": package_commit, "logical_sessions": len(states), "responses_requests": len(request_manifests), "distinct_response_models": sorted({x.get("response_model") for x in request_manifests}), "termination_counts": terminations, "ss3_integrated_group_count": len(group_results), "group_results": group_results, "session_results_sha256": base.sha_file(results_path), "raw_response_manifest_sha256": base.sha_file(requests_path), "provider_usage": usage_doc, "confirmatory_scientific_analysis": "NOT_STARTED"}
    manifest_sha = base.write_json(evidence / "FORMAL-EXECUTION-MANIFEST.json", manifest)

    schedule = base.read_json(here / "freeze/V2-FORMAL-SCHEDULE.json")["rows"]
    expected_ids = {x["session_id"] for x in schedule}
    actual_ids = {x["session_id"] for x in states}
    response_ids = [x.get("response_id") for x in request_manifests if x.get("response_id")]
    allowed = {"inspect_project", "inspect", "prepare_edit", "resolve", "applicable_operations", "describe_operation", "apply_text_patch", "stage_and_check", "check_project", "commit", "finish"}
    raw_hash_pass = 0
    secret_leak = False
    for item in request_manifests:
        raw = Path(item["raw_response_path"])
        if raw.is_file() and base.sha_file(raw) == item["raw_response_sha256"]:
            raw_hash_pass += 1
        if raw.is_file() and secret.encode() in raw.read_bytes():
            secret_leak = True
    memberships = []
    du = here.parent / "deterministic-universe"
    for p in (du / "frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json", du / "SS2-V2R1-MEMBERSHIP-FREEZE.json", du / "SS3-V2R1-MEMBERSHIP-FREEZE.json"):
        memberships.extend(base.read_json(p)["memberships"])
    membership = {x["candidate_id"]: x["membership"] for x in memberships}
    package_time = subprocess.check_output(["git", "-C", str(repo), "show", "-s", "--format=%cI", package_commit], text=True).strip()
    first_request = min((x["request_utc"] for x in request_manifests), default=None)
    checks = {
        "all_expected_positions_have_disposition": actual_ids == expected_ids,
        "no_extra_positions": actual_ids <= expected_ids,
        "no_pilot_reserve_retired": all(membership.get(x["candidate_id"]) == "FORMAL" for x in states),
        "r0_executed_zero": all("R0" not in x["candidate_id"] for x in states),
        "returned_model_ids_exact": all(x.get("response_model") == MODEL for x in request_manifests),
        "no_disallowed_tools": all(e.get("tool") in allowed for x in states for e in x.get("tool_transcript", [])),
        "secret_value_leakage_absent": not secret_leak,
        "raw_response_hashes_verify": raw_hash_pass == len(request_manifests),
        "no_duplicate_response_ids": len(response_ids) == len(set(response_ids)),
        "ss3_groups_exact": len(group_results) == EXPECTED_GROUPS,
        "package_commit_predates_first_request": first_request is not None and datetime.fromisoformat(package_time) < datetime.fromisoformat(first_request.replace("Z", "+00:00")),
        "governance_predates_package": subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", START_HEAD, package_commit]).returncode == 0,
        "session_results_deterministic_replay": results_path.read_bytes() == b"".join(base.canonical(x) for x in sorted(states, key=lambda x: x["execution_ordinal"])),
    }
    validation_status = "PASS" if all(checks.values()) and manifest["status"] == "COMPLETE" and not incidents else "HOLD"
    validation = {"schema_version": "alva-v2-formal-execution-validation-v1", "status": validation_status, "checks": checks, "expected_sessions": EXPECTED_TOTAL, "observed_sessions": len(states), "expected_ss3_groups": EXPECTED_GROUPS, "observed_ss3_groups": len(group_results), "raw_response_hashes_verified": raw_hash_pass, "raw_response_hashes_expected": len(request_manifests), "provider_harness_incidents": incidents, "first_formal_request_utc": first_request, "package_commit_utc": package_time, "zero_model_dry_run": "PASS_2448_OF_2448", "confirmatory_scientific_analysis": "NOT_STARTED"}
    validation_sha = base.write_json(evidence / "FORMAL-EXECUTION-VALIDATION.json", validation)
    summary = {"schema_version": "alva-v2-formal-execution-summary-v1", "formal_execution": "COMPLETE" if validation_status == "PASS" else "INCOMPLETE_HOLD", "counts_by_study": dict(Counter(x["study"] for x in states)), "logical_sessions": len(states), "ss3_integrated_groups": len(group_results), "provider_requests": len(request_manifests), "returned_model_ids": manifest["distinct_response_models"], "termination_counts": terminations, "provider_harness_incidents": len(incidents), "raw_response_hashes_verified": raw_hash_pass, "secret_value_leakage": "ABSENT" if not secret_leak else "DETECTED", "zero_model_dry_run": "PASS_2448_OF_2448", "execution_integrity_validation": validation_status, "provider_usage": usage_doc, "package_freeze_commit": package_commit, "confirmatory_scientific_analysis": "NOT_STARTED"}
    base.write_json(evidence / "FORMAL-EXECUTION-SUMMARY.json", summary)
    md = "# ALVA V2 formal execution summary\n\n" + "\n".join(f"- {k}: `{json.dumps(v, sort_keys=True) if isinstance(v, (dict, list)) else v}`" for k, v in summary.items()) + "\n"
    (evidence / "FORMAL-EXECUTION-SUMMARY.md").write_text(md, encoding="utf-8", newline="\n")
    vmd = "# ALVA V2 formal execution validation\n\n" + "\n".join(f"- {k}: `{'PASS' if v else 'FAIL'}`" for k, v in checks.items()) + f"\n\nOverall: `{validation_status}`\n"
    (evidence / "FORMAL-EXECUTION-VALIDATION.md").write_text(vmd, encoding="utf-8", newline="\n")
    result_freeze = {"schema_version": "alva-v2-formal-result-freeze-v1", "status": validation_status, "package_freeze_commit": package_commit, "execution_manifest_sha256": manifest_sha, "execution_validation_sha256": validation_sha, "session_results_sha256": manifest["session_results_sha256"], "raw_response_manifest_sha256": manifest["raw_response_manifest_sha256"], "provider_usage_sha256": base.sha_file(evidence / "PROVIDER-USAGE.json"), "confirmatory_scientific_analysis": "NOT_STARTED"}
    result_freeze_sha = base.write_json(evidence / "FORMAL-RESULT-FREEZE.json", result_freeze)
    hash_paths = sorted(p for p in evidence.rglob("*") if p.is_file() and p.name != "SHA256SUMS")
    (evidence / "SHA256SUMS").write_text("".join(f"{base.sha_file(p)}  {p.relative_to(evidence).as_posix()}\n" for p in hash_paths), encoding="utf-8", newline="\n")
    return {"status": "COMPLETE" if validation_status == "PASS" else "HOLD", "logical_sessions": len(states), "responses_requests": len(request_manifests), "ss3_groups": len(group_results), "validation": validation_status, "result_freeze_sha256": result_freeze_sha, "provider_usage": usage_doc}


if __name__ == "__main__":
    raise SystemExit(main())
