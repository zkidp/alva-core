#!/usr/bin/env python3
"""Freeze an interrupted formal run without scientific interpretation."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path


EXPECTED = {"SS1-V2": 720, "SS2-V2": 864, "SS3-V2": 864}
EXPECTED_TOTAL = 2448
PACKAGE_COMMIT = "ce87741ff15f1d375aa1845d7f0f434f038f47b9"
START_HEAD = "1e56737acc593a4ec216cef89b5f2221da107404"
MODEL = "gpt-5.6-luna"
BLOCKER = "HOLD_V2_PROVIDER_FATAL_HTTP_400_MAX_OUTPUT_TOKENS_BELOW_PROVIDER_MINIMUM"
PRICE = {"input_uncached": 0.20, "input_cached": 0.02, "cache_write": 0.25, "output": 1.20}


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: object) -> str:
    data = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    path.write_bytes(data)
    return sha_bytes(data)


def cost_of(usage: dict) -> float:
    inputs = int(usage.get("input_tokens") or 0)
    cached = min(inputs, int(usage.get("cached_tokens") or 0))
    return ((inputs - cached) * PRICE["input_uncached"] + cached * PRICE["input_cached"] + int(usage.get("cache_write_tokens") or 0) * PRICE["cache_write"] + int(usage.get("output_tokens") or 0) * PRICE["output"]) / 1_000_000


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, required=True)
    args = ap.parse_args()
    repo = args.repo_root.resolve()
    here = Path(__file__).resolve().parent
    evidence = here / "results"
    state_root = evidence / "session-state"
    schedule = read_json(here / "freeze/V2-FORMAL-SCHEDULE.json")["rows"]
    expected_ids = {x["session_id"] for x in schedule}
    states = [read_json(p) for p in sorted(state_root.glob("*.json"))]
    actual_ids = {x["session_id"] for x in states}
    if len(states) != len(actual_ids):
        raise RuntimeError("HOLD_V2_DUPLICATE_SESSION_STATE")

    manifest_paths = sorted((evidence / "raw-responses").rglob("*.manifest.json"))
    request_manifests = [read_json(p) for p in manifest_paths]
    raw_hash_pass = 0
    secret = os.environ.get("OPENAI_API_KEY", "").strip().encode()
    if not secret:
        raise RuntimeError("HOLD_V2_SECRET_REQUIRED_FOR_LEAKAGE_VALIDATION")
    secret_leak = False
    provider_errors = []
    for path, item in zip(manifest_paths, request_manifests):
        raw = path.with_name(path.name.replace(".manifest.json", ".json"))
        if raw.is_file() and sha_file(raw) == item["raw_response_sha256"]:
            raw_hash_pass += 1
        if raw.is_file() and secret in raw.read_bytes():
            secret_leak = True
        if item.get("http_status") != 200:
            body = read_json(raw)
            provider_errors.append({"session_id": item["session_id"], "local_request_id": item["local_request_id"], "http_status": item["http_status"], "request_ordinal": item["request_ordinal"], "raw_response_sha256": item["raw_response_sha256"], "provider_error": body.get("error")})
    for path in sorted(state_root.glob("*.json")):
        if secret in path.read_bytes():
            secret_leak = True

    usage = Counter()
    for item in request_manifests:
        usage.update(item.get("usage", {}))
    actual_cost = sum(cost_of(x.get("usage", {})) for x in request_manifests)
    response_ids = [x["response_id"] for x in request_manifests if x.get("response_id")]
    returned_models = sorted({x.get("response_model") for x in request_manifests if x.get("response_model")})
    incidents = [{"session_id": x["session_id"], "study": x["study"], "execution_ordinal": x["execution_ordinal"], "terminal_disposition": x["terminal_disposition"], "error": x.get("error")} for x in states if x["terminal_disposition"] in {"PROVIDER_FATAL_ERROR", "HARNESS_FATAL_ERROR"}]
    if len(incidents) != 1 or len(provider_errors) != 1:
        raise RuntimeError("HOLD_V2_UNEXPECTED_INCIDENT_SET")
    error = provider_errors[0]["provider_error"]
    if error.get("param") != "max_output_tokens" or error.get("code") != "integer_below_min_value" or "got 3" not in error.get("message", ""):
        raise RuntimeError("HOLD_V2_UNEXPECTED_PROVIDER_ERROR")

    memberships = []
    du = here.parent / "deterministic-universe"
    for path in (du / "frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json", du / "SS2-V2R1-MEMBERSHIP-FREEZE.json", du / "SS3-V2R1-MEMBERSHIP-FREEZE.json"):
        memberships.extend(read_json(path)["memberships"])
    membership = {x["candidate_id"]: x["membership"] for x in memberships}
    package_time = subprocess.check_output(["git", "-C", str(repo), "show", "-s", "--format=%cI", PACKAGE_COMMIT], text=True).strip()
    first_request = min(x["request_utc"] for x in request_manifests)
    termination_counts = dict(Counter(x["terminal_disposition"] for x in states))
    counts_by_study = dict(Counter(x["study"] for x in states))

    session_path = evidence / "FORMAL-SESSION-RESULTS-PARTIAL.jsonl"
    request_path = evidence / "RAW-RESPONSE-MANIFEST-PARTIAL.jsonl"
    session_path.write_bytes(b"".join(canonical(x) for x in sorted(states, key=lambda x: x["execution_ordinal"])))
    request_path.write_bytes(b"".join(canonical(x) for x in request_manifests))
    usage_doc = {"schema_version": "alva-v2-formal-provider-usage-v1", "status": "PARTIAL_FROZEN_HOLD", "responses_requests": len(request_manifests), **dict(usage), "actual_usd_cost": actual_cost, "formal_usd_ceiling": None, "reasoning_tokens_not_double_counted": True}
    write_json(evidence / "PROVIDER-USAGE.json", usage_doc)
    write_json(evidence / "PROVIDER-HARNESS-INCIDENTS.json", {"schema_version": "alva-v2-formal-incidents-v1", "status": "FROZEN_HOLD", "blocker": BLOCKER, "count": 1, "incidents": incidents, "provider_errors": provider_errors})

    checks = {
        "observed_positions_unique": len(states) == len(actual_ids),
        "observed_positions_are_scheduled": actual_ids <= expected_ids,
        "missing_positions_exact": len(expected_ids - actual_ids) == EXPECTED_TOTAL - len(states),
        "formal_membership_only": all(membership.get(x["candidate_id"]) == "FORMAL" for x in states),
        "r0_executed_zero": all("R0" not in x["candidate_id"] for x in states),
        "returned_model_ids_exact": returned_models == [MODEL],
        "raw_response_hashes_verify": raw_hash_pass == len(request_manifests),
        "no_duplicate_response_ids": len(response_ids) == len(set(response_ids)),
        "secret_value_leakage_absent": not secret_leak,
        "package_commit_predates_first_request": datetime.fromisoformat(package_time) < datetime.fromisoformat(first_request.replace("Z", "+00:00")),
        "governance_predates_package": subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", START_HEAD, PACKAGE_COMMIT]).returncode == 0,
        "blocker_evidence_exact": len(provider_errors) == 1 and error.get("param") == "max_output_tokens" and error.get("code") == "integer_below_min_value",
        "all_expected_positions_complete": actual_ids == expected_ids,
    }
    validation = {"schema_version": "alva-v2-formal-execution-validation-v1", "status": "INCOMPLETE_HOLD", "blocker": BLOCKER, "checks": checks, "expected_sessions": EXPECTED_TOTAL, "observed_dispositions": len(states), "evaluated_sessions": len(states) - len(incidents), "missing_sessions": EXPECTED_TOTAL - len(states), "expected_ss3_integrated_groups": 432, "observed_ss3_integrated_groups": 0, "raw_response_hashes_verified": raw_hash_pass, "raw_response_hashes_expected": len(request_manifests), "zero_model_dry_run": "PASS_2448_OF_2448", "first_formal_request_utc": first_request, "package_commit_utc": package_time, "confirmatory_scientific_analysis": "NOT_STARTED"}
    validation_sha = write_json(evidence / "FORMAL-EXECUTION-VALIDATION.json", validation)
    manifest = {"schema_version": "alva-v2-formal-execution-manifest-v1", "status": "INCOMPLETE_HOLD", "blocker": BLOCKER, "package_freeze_commit": PACKAGE_COMMIT, "expected_counts_by_study": EXPECTED, "observed_counts_by_study": counts_by_study, "expected_logical_sessions": EXPECTED_TOTAL, "observed_dispositions": len(states), "evaluated_sessions": len(states) - len(incidents), "pending_sessions": EXPECTED_TOTAL - len(states), "responses_requests": len(request_manifests), "distinct_response_models": returned_models, "termination_counts": termination_counts, "ss3_integrated_group_count": 0, "session_results_sha256": sha_file(session_path), "raw_response_manifest_sha256": sha_file(request_path), "provider_usage": usage_doc, "confirmatory_scientific_analysis": "NOT_STARTED"}
    manifest_sha = write_json(evidence / "FORMAL-EXECUTION-MANIFEST.json", manifest)
    summary = {"schema_version": "alva-v2-formal-execution-summary-v1", "formal_execution": "INCOMPLETE_HOLD", "blocker": BLOCKER, "expected_counts_by_study": EXPECTED, "observed_counts_by_study": counts_by_study, "observed_dispositions": len(states), "evaluated_sessions": len(states) - len(incidents), "pending_sessions": EXPECTED_TOTAL - len(states), "provider_requests": len(request_manifests), "returned_model_ids": returned_models, "provider_harness_incidents": 1, "termination_counts": termination_counts, "raw_response_hashes_verified": raw_hash_pass, "secret_value_leakage": "ABSENT" if not secret_leak else "DETECTED", "zero_model_dry_run": "PASS_2448_OF_2448", "execution_integrity_validation": "INCOMPLETE_HOLD", "provider_usage": usage_doc, "package_freeze_commit": PACKAGE_COMMIT, "confirmatory_scientific_analysis": "NOT_STARTED"}
    write_json(evidence / "FORMAL-EXECUTION-SUMMARY.json", summary)
    (evidence / "FORMAL-EXECUTION-SUMMARY.md").write_text("# ALVA V2 formal execution summary\n\n" + "\n".join(f"- {k}: `{json.dumps(v, sort_keys=True) if isinstance(v, (dict, list)) else v}`" for k, v in summary.items()) + "\n", encoding="utf-8", newline="\n")
    (evidence / "FORMAL-EXECUTION-VALIDATION.md").write_text("# ALVA V2 formal execution validation\n\n" + "\n".join(f"- {k}: `{'PASS' if v else 'FAIL'}`" for k, v in checks.items()) + f"\n\nOverall: `INCOMPLETE_HOLD`\n\nBlocker: `{BLOCKER}`\n", encoding="utf-8", newline="\n")
    result_freeze = {"schema_version": "alva-v2-formal-result-freeze-v1", "status": "INCOMPLETE_HOLD", "blocker": BLOCKER, "package_freeze_commit": PACKAGE_COMMIT, "execution_manifest_sha256": manifest_sha, "execution_validation_sha256": validation_sha, "session_results_sha256": manifest["session_results_sha256"], "raw_response_manifest_sha256": manifest["raw_response_manifest_sha256"], "provider_usage_sha256": sha_file(evidence / "PROVIDER-USAGE.json"), "confirmatory_scientific_analysis": "NOT_STARTED"}
    freeze_sha = write_json(evidence / "FORMAL-RESULT-FREEZE.json", result_freeze)
    hash_paths = sorted(p for p in evidence.rglob("*") if p.is_file() and p.name != "SHA256SUMS")
    (evidence / "SHA256SUMS").write_text("".join(f"{sha_file(p)}  {p.relative_to(evidence).as_posix()}\n" for p in hash_paths), encoding="utf-8", newline="\n")
    print(json.dumps({"status": "INCOMPLETE_HOLD", "blocker": BLOCKER, "observed_dispositions": len(states), "evaluated_sessions": len(states) - len(incidents), "pending_sessions": EXPECTED_TOTAL - len(states), "provider_requests": len(request_manifests), "raw_hashes_verified": raw_hash_pass, "returned_models": returned_models, "result_freeze_sha256": freeze_sha}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
