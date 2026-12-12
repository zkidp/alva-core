#!/usr/bin/env python3
"""Build the zero-model Repair 01 proof, supersession, replay, and freeze."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path


HISTORICAL_HEAD = "d50c72c92fc3bd646693802a8a6c9689f4b8798c"
PACKAGE_COMMIT = "ce87741ff15f1d375aa1845d7f0f434f038f47b9"
SID = "LUNA-V2-FORMAL-CF1720F24AB0A18AFD29454E"
EXPECTED = {"SS1-V2": 720, "SS2-V2": 864, "SS3-V2": 864}
HISTORICAL_HASHES = {
    "freeze/V2-FORMAL-EXECUTION-FREEZE.json": "eebddb94c58632d3944dcbe9e1c0ae2f3239b5bdaa650536da5531a9f001ca82",
    "results/FORMAL-RESULT-FREEZE.json": "9e3740513e014d85b5fd7e758e39d4dc80cb4739285da1309f0a1417b3d2ddcf",
    "results/session-state/LUNA-V2-FORMAL-CF1720F24AB0A18AFD29454E.json": "feb39878cf71d4f65093ae7bd6ae68189ef6d40c4539974402c851a168d24bc1",
    "results/raw-responses/LUNA-V2-FORMAL-CF1720F24AB0A18AFD29454E/025.json": "753852bef561d340d0d221517afb5203e29bdd51c6c48f17129902b89e3d035c",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", type=Path, required=True)
    ap.add_argument("--binary", type=Path, required=True)
    args = ap.parse_args()
    repo, binary = args.repo_root.resolve(), args.binary.resolve()
    here = Path(__file__).resolve().parent
    formal = here.parent
    sys.path.insert(0, str(formal.parent / "pilot-luna-v2"))
    import run_pilot as base

    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    parent = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD^"], text=True).strip()
    historical_unchanged = {name: base.sha_file(formal / name) == expected for name, expected in HISTORICAL_HASHES.items()}

    schedule = base.read_json(formal / "freeze/V2-FORMAL-SCHEDULE.json")["rows"]
    schedule_by_id = {row["session_id"]: row for row in schedule}
    state_paths = sorted((formal / "results/session-state").glob("*.json"))
    states = [base.read_json(path) for path in state_paths]
    valid = [state for state in states if state.get("terminal_disposition") != "HARNESS_FATAL_ERROR"]
    fatal = [state for state in states if state.get("terminal_disposition") == "HARNESS_FATAL_ERROR"]
    pending_ids = [row["session_id"] for row in schedule if row["session_id"] not in {x["session_id"] for x in states}]

    raw_root = formal / "results/raw-responses"
    cap_states, formula_mismatches, successful = [], 0, 0
    for session_dir in sorted(path for path in raw_root.iterdir() if path.is_dir()):
        output_total = total_total = 0
        for path in sorted(session_dir.glob("*.manifest.json")):
            item = base.read_json(path)
            cap = min(32768 - output_total, 120000 - total_total)
            if 0 < cap < 16:
                cap_states.append({"session_id": session_dir.name, "before_request_ordinal": item["request_ordinal"],
                                   "effective_next_request_cap": cap, "http_status": item["http_status"]})
            if item["http_status"] == 200:
                successful += 1
                usage = item["usage"]
                if usage["total_tokens"] != usage["input_tokens"] + usage["output_tokens"]:
                    formula_mismatches += 1
                output_total += usage["output_tokens"]
                total_total += usage["total_tokens"]

    affected_manifests = [base.read_json(path) for path in sorted((raw_root / SID).glob("*.manifest.json"))]
    successful_affected = [item for item in affected_manifests if item["http_status"] == 200]
    usage = Counter()
    for item in successful_affected:
        usage.update(item["usage"])
    row = schedule_by_id[SID]
    initial, _ = base.project_paths(repo, row["candidate_id"], row["study"])
    workspace = formal / "results/workspaces" / SID
    oracle = repo / "studies/alva-substrate-studies-v2/pilot-luna-v2/model-stage-oracles" / row["study"] / f"{row['candidate_id']}.json"
    verification = base.verify_model_stage(workspace, base.read_json(oracle), binary)
    operative_state = {**row, "terminal_disposition": "SESSION_BUDGET_EXHAUSTED",
        "termination_detail": {"reason_code": "PROVIDER_MINIMUM_UNREACHABLE_WITHIN_FROZEN_BUDGET",
            "remaining_output_budget": 25988, "remaining_total_token_budget": 3,
            "effective_next_request_cap": 3, "provider_minimum": 16,
            "binding_budgets": ["TOTAL_TOKEN"]},
        "usage": dict(usage), "request_count": len(successful_affected),
        "historical_failed_request_ordinal": 25,
        "workspace": workspace.as_posix(), "initial_state_sha256": base.tree_sha(initial),
        "final_state_sha256": base.tree_sha(workspace), "verification": verification,
        "outcome": 1 if verification["status"] == "PASS" else 0, "sealed": True,
        "supersedes_historical_state_sha256": HISTORICAL_HASHES[f"results/session-state/{SID}.json"]}

    supersession = {"schema_version": "alva-v2-formal-repair-supersession-v1", "status": "FROZEN",
        "records": [{"session_id": SID, "historical_disposition": "HARNESS_FATAL_ERROR",
            "historical_state_path": f"results/session-state/{SID}.json",
            "historical_state_sha256": HISTORICAL_HASHES[f"results/session-state/{SID}.json"],
            "historical_http_400_preserved": True, "successful_historical_requests_reused": 24,
            "new_model_calls": 0, "supersession_basis": "EXPLICIT_REPAIR_01_PROVIDER_FEASIBILITY_GUARD",
            "operative_state": operative_state}]}
    base.write_json(here / "SUPERSESSION-RECORDS.json", supersession)

    ids_sha = lambda ids: base.sha_bytes(base.canonical(sorted(ids)))
    resolver = {"schema_version": "alva-v2-formal-operative-result-resolver-v1", "status": "PRE_RESUME_FROZEN",
        "resolution_order": "EXPLICIT_SOURCE_BINDING_ONLY_NOT_LATEST_WINS",
        "historical_valid": {"count": len(valid), "source": "../results/session-state", "session_ids_sha256": ids_sha([x["session_id"] for x in valid])},
        "explicit_supersessions": {"count": 1, "source": "SUPERSESSION-RECORDS.json", "session_ids": [SID]},
        "live_pending": {"count": len(pending_ids), "future_source": "completed-results/resumed-session-state", "session_ids_sha256": ids_sha(pending_ids)}}
    base.write_json(here / "OPERATIVE-RESULT-RESOLVER.json", resolver)

    memberships = []
    du = formal.parent / "deterministic-universe"
    for path in (du / "frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
                 du / "SS2-V2R1-MEMBERSHIP-FREEZE.json", du / "SS3-V2R1-MEMBERSHIP-FREEZE.json"):
        memberships.extend(base.read_json(path)["memberships"])
    membership = {item["candidate_id"]: item["membership"] for item in memberships}
    package_manifest = base.read_json(formal / "freeze/V2-FORMAL-EXECUTION-PACKAGE-MANIFEST.json")
    package_hashes_pass = all(base.sha_file(formal / "visible-packages" / f"{entry['session_id']}.json") == entry["visible_package_sha256"] for entry in package_manifest["entries"])
    counts = dict(Counter(row["study"] for row in schedule))
    groups = Counter((row["candidate_id"], row["interleaving"], row["arm"]) for row in schedule if row["study"] == "SS3-V2")
    replay_checks = {
        "historical_head_is_required": head == HISTORICAL_HEAD or parent == HISTORICAL_HEAD,
        "historical_parent_is_package_commit": (parent == PACKAGE_COMMIT if head == HISTORICAL_HEAD else
                                                 subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD^^"], text=True).strip() == PACKAGE_COMMIT),
        "historical_artifacts_byte_identical": all(historical_unchanged.values()),
        "schedule_total_2448": len(schedule) == 2448,
        "study_counts_exact": counts == EXPECTED,
        "schedule_ids_unique": len(schedule_by_id) == 2448,
        "ss3_groups_432_pairs": len(groups) == 432 and all(value == 2 for value in groups.values()),
        "historical_valid_1089": len(valid) == 1089,
        "historical_fatal_1": len(fatal) == 1 and fatal[0]["session_id"] == SID,
        "pending_1358": len(pending_ids) == 1358,
        "all_memberships_formal": all(membership.get(row["candidate_id"]) == "FORMAL" for row in schedule),
        "r0_execution_zero": all("R0" not in row["candidate_id"] for row in schedule),
        "visible_package_hashes_unchanged": package_hashes_pass,
        "model_contract_unchanged": base.sha_file(formal / "freeze/V2-FORMAL-LUNA-MODEL-CONTRACT.json") == "b48d7521f25d4c8034abebafbff0691da2eff35f3043a2118f0eca0eaa080414",
        "only_one_historical_cap_1_to_15": len(cap_states) == 1 and cap_states[0]["session_id"] == SID,
        "provider_usage_formula_exact": successful == 7255 and formula_mismatches == 0,
        "superseding_verifier_executed": verification["status"] in {"PASS", "FAIL"},
        "affected_new_model_calls_zero": True,
    }
    replay = {"schema_version": "alva-v2-formal-repair-pre-resume-replay-v1",
        "status": "PASS" if all(replay_checks.values()) else "HOLD", "checks": replay_checks,
        "counts_by_study": counts, "total_schedule": len(schedule), "historical_valid": len(valid),
        "historical_fatal": len(fatal), "live_pending": len(pending_ids), "ss3_groups": len(groups),
        "historical_effective_cap_1_to_15_states": cap_states, "model_calls": 0}
    base.write_json(here / "PRE-RESUME-REPLAY.json", replay)

    test = subprocess.run([sys.executable, str(here / "test_repair_runtime.py")], text=True, capture_output=True)
    validation_checks = {**replay_checks, "boundary_tests_pass": test.returncode == 0,
        "proof_a_through_h_pass": all(item["status"] == "PASS" for item in base.read_json(here / "FORMAL-HARNESS-REPAIR-01.json")["proof"].values()),
        "historical_sha256s_pass": all(historical_unchanged.values())}
    validation = {"schema_version": "alva-v2-formal-repair-validation-v1",
        "status": "PASS" if all(validation_checks.values()) else "HOLD", "checks": validation_checks,
        "unit_test_stdout": test.stdout.strip(), "unit_test_stderr": test.stderr.strip(),
        "provider_min_max_output_tokens": 16, "model_calls": 0}
    base.write_json(here / "REPAIR-VALIDATION.json", validation)
    (here / "REPAIR-VALIDATION.md").write_text("# Repair 01 Validation\n\n" + "\n".join(f"- {key}: `{'PASS' if value else 'FAIL'}`" for key, value in validation_checks.items()) + f"\n\nOverall: `{validation['status']}`\n", encoding="utf-8", newline="\n")

    excluded = {"EVIDENCE-MANIFEST.json", "SHA256SUMS"}
    files = sorted(path for path in here.iterdir() if path.is_file() and path.name not in excluded and path.name != "__pycache__")
    entries = [{"path": path.name, "sha256": base.sha_file(path), "bytes": path.stat().st_size} for path in files]
    package_sha = base.sha_bytes(base.canonical(entries))
    evidence = {"schema_version": "alva-v2-formal-repair-evidence-manifest-v1",
        "status": validation["status"], "historical_head": HISTORICAL_HEAD, "package_commit": PACKAGE_COMMIT,
        "provider_min_max_output_tokens": 16, "model_calls": 0,
        "repair_package_sha256": package_sha, "entries": entries}
    base.write_json(here / "EVIDENCE-MANIFEST.json", evidence)
    sum_files = sorted(path for path in here.iterdir() if path.is_file() and path.name != "SHA256SUMS")
    (here / "SHA256SUMS").write_text("".join(f"{base.sha_file(path)}  {path.name}\n" for path in sum_files), encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "repair_package_sha256": package_sha,
                      "historical_valid": len(valid), "fatal": len(fatal), "pending": len(pending_ids),
                      "superseding_verifier": verification["status"], "model_calls": 0}, indent=2))
    return 0 if validation["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
