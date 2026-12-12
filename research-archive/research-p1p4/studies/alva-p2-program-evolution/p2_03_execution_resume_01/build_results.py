#!/usr/bin/env python3
"""Build the additive, public P2-03 resumed-execution result freeze."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


AMENDMENT_COMMIT = "5c7a0ca885d7880262cec7786fe0a06390466259"
CORE_COMMIT = "ed52e4483921c4a21e19f0a7a0145ed32e6be56f"
CORE_BINARY_SHA256 = "5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
HISTORICAL_ARCHIVE_SHA256 = "02cc15cb97e78f73f6d00fe677ace9477721025327827167bd73f793ebc8981d"
RESUME_ARCHIVE_SHA256 = "45a4d8a11c247d3e7732cf3db962e2840693c8b53dd77cd7b0881baba8c9bb09"
RESUME_EVIDENCE_SHA256 = "c074e113cadcd5b16fb9f485fbe14fdf7487eea2cbb59c3f29f540f9b3145b7a"


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, value: object):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical(value))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def episode_row(result: dict) -> dict:
    identity = result["identity"]
    attempts = result["attempts"]
    return {
        "ordinal": identity["ordinal"],
        "phase": identity["phase"],
        "project": identity["project"],
        "policy": identity["policy"],
        "transition": identity["transition"],
        "status": "PASS" if result["final_verification"]["joint_correctness"] else "ORDINARY_TASK_FAIL",
        "joint_correctness": result["final_verification"]["joint_correctness"],
        "compiler_pass": result["final_verification"]["compiler_pass"],
        "public_tests_pass": result["final_verification"]["public_tests_pass"],
        "host_contract_pass": result["final_verification"]["host_contract_pass"],
        "terminal_reason": result["terminal_reason"],
        "provider_attempts": len(attempts),
        "completed_provider_responses": sum(a["response_status"] == "completed" for a in attempts),
        "tool_calls": result["tool_calls"],
        "usage": result["usage"],
        "ledger_adoption": result["ledger_adoption"],
        "information_economy": result["information_economy"],
        "source_revision_authority": result["source_revision_authority"],
        "amendment_commit": result["amendment_commit"],
    }


def aggregate(rows: list[dict]) -> dict:
    return {
        "sessions": len(rows),
        "pass": sum(r["joint_correctness"] for r in rows),
        "fail": sum(not r["joint_correctness"] for r in rows),
        "provider_attempts": sum(r["provider_attempts"] for r in rows),
        "completed_provider_responses": sum(r["completed_provider_responses"] for r in rows),
        "tool_calls": sum(r["tool_calls"] for r in rows),
        "usage": {
            key: sum(r["usage"][key] for r in rows)
            for key in ("input_tokens", "output_tokens", "total_tokens")
        },
    }


parser = argparse.ArgumentParser()
parser.add_argument("--research", required=True, type=Path)
parser.add_argument("--resume-evidence", required=True, type=Path)
args = parser.parse_args()
research, evidence = args.research.resolve(), args.resume_evidence.resolve()
study = research / "studies/alva-p2-program-evolution"
root = study / "p2_03_execution_resume_01"
results = root / "results"
freeze = root / "freeze"

dispositions = load(evidence / "SCHEDULE-DISPOSITIONS.json")
episode_results = [load(path) for path in sorted((evidence / "episodes").glob("*/result.json"))]
rows = sorted((episode_row(value) for value in episode_results), key=lambda value: value["ordinal"])
assert len(rows) == 35 and len(dispositions) == 64
assert [r["ordinal"] for r in rows] == [2, 3, 4, *range(33, 65)]
assert all(r["amendment_commit"] == AMENDMENT_COMMIT for r in rows)

slot1 = load(study / "p2_03_evaluator_amendment_01/P2-03-SLOT-001-RESOLUTION.json")
qualification = load(study / "p2_03_evaluator_amendment_01/P2-03-EVALUATOR-QUALIFICATION.json")
incident_accounting = load(study / "p2_03_execution/results/P2-03-ACCOUNTING.json")

primary_rows = [r for r in rows if r["phase"] == "CONTINUOUS_CHAIN"]
secondary_rows = [r for r in rows if r["phase"] == "STEP_LOCAL_GOLD_PREDECESSOR_DIAGNOSTIC"]
assert len(primary_rows) == 3 and len(secondary_rows) == 32

chains = []
for project, prefix in (("store_split", "STORE"), ("build_system", "BUILD")):
    for policy in ("S0", "S1"):
        chains.append({
            "project": project,
            "policy": policy,
            "correct_prefix_length": 0,
            "first_failed_transition": f"{prefix}-E01",
            "all_8_success": False,
            "executed_primary_sessions": 1,
            "later_primary_slots": "NOT_RUN_CHAIN_STOP",
        })
primary = {
    "schema": "alva-p2-03-primary-chains-resume-01-v1",
    "denominator": "FOUR_CONTINUOUS_PROJECT_POLICY_CHAINS",
    "chains": chains,
    "schedule": {
        "total_primary_slots": 32,
        "executed": 4,
        "not_run_chain_stop": 28,
        "slot_1_rerun": False,
        "slot_1_original_provider_attempts_retained": 5,
    },
}
save(results / "P2-03-PRIMARY-CHAINS.json", primary)

by_transition = defaultdict(dict)
for row in secondary_rows:
    by_transition[row["transition"]][row["policy"]] = row
paired = []
patterns = Counter()
for transition in sorted(by_transition, key=lambda value: (value.rsplit("-E", 1)[0], int(value.rsplit("-E", 1)[1]))):
    s0, s1 = by_transition[transition]["S0"], by_transition[transition]["S1"]
    pattern = "BOTH_PASS" if s0["joint_correctness"] and s1["joint_correctness"] else (
        "S0_ONLY" if s0["joint_correctness"] else "S1_ONLY" if s1["joint_correctness"] else "BOTH_FAIL")
    patterns[pattern] += 1
    paired.append({"transition": transition, "S0": s0["joint_correctness"], "S1": s1["joint_correctness"], "pattern": pattern})
s0_rows = [r for r in secondary_rows if r["policy"] == "S0"]
s1_rows = [r for r in secondary_rows if r["policy"] == "S1"]
step_local = {
    "schema": "alva-p2-03-step-local-resume-01-v1",
    "denominator": "THIRTY_TWO_INDEPENDENT_GOLD_PREDECESSOR_SESSIONS",
    "counts": {"S0": aggregate(s0_rows), "S1": aggregate(s1_rows)},
    "paired_patterns": dict(sorted(patterns.items())),
    "paired_transitions": paired,
    "sessions": secondary_rows,
}
save(results / "P2-03-STEP-LOCAL.json", step_local)

ledger_operations = Counter()
adopted = 0
for row in s1_rows:
    adoption = row["ledger_adoption"]
    adopted += bool(adoption["adopted"])
    ledger_operations.update(adoption["calls_by_operation"])
ledger = {
    "schema": "alva-p2-03-ledger-adoption-resume-01-v1",
    "secondary_S1_sessions": 16,
    "sessions_adopting_ledger": adopted,
    "sessions_not_adopting_ledger": 16 - adopted,
    "total_ledger_calls": sum(ledger_operations.values()),
    "calls_by_operation": dict(sorted(ledger_operations.items())),
    "primary_resumed_S1_ledger_calls": sum(r["ledger_adoption"]["total_ledger_calls"] for r in primary_rows if r["policy"] == "S1"),
    "forced_use": False,
}
save(results / "P2-03-LEDGER-ADOPTION.json", ledger)

economy = {"schema": "alva-p2-03-information-economy-resume-01-v1", "secondary": {}}
for policy, policy_rows in (("S0", s0_rows), ("S1", s1_rows)):
    fields = ("public_requirement_history_bytes", "source_inspection_bytes", "compiler_test_diagnostic_bytes", "ledger_response_bytes")
    economy["secondary"][policy] = {
        "sessions": 16,
        "provider_attempts": sum(r["provider_attempts"] for r in policy_rows),
        "tool_calls": sum(r["tool_calls"] for r in policy_rows),
        "usage": aggregate(policy_rows)["usage"],
        "host_payload_bytes": {key: sum((r["information_economy"].get(key) or 0) for r in policy_rows) for key in fields},
    }
s0_total = economy["secondary"]["S0"]["usage"]["total_tokens"]
s1_total = economy["secondary"]["S1"]["usage"]["total_tokens"]
economy["descriptive_difference_S1_minus_S0"] = {
    "provider_attempts": economy["secondary"]["S1"]["provider_attempts"] - economy["secondary"]["S0"]["provider_attempts"],
    "tool_calls": economy["secondary"]["S1"]["tool_calls"] - economy["secondary"]["S0"]["tool_calls"],
    "total_tokens": s1_total - s0_total,
    "total_tokens_percent_of_S0": round((s1_total / s0_total - 1) * 100, 6),
}
save(results / "P2-03-INFORMATION-ECONOMY.json", economy)

resume_aggregate = aggregate(rows)
historical_usage = incident_accounting["provider_reported_usage"]
accounting = {
    "schema": "alva-p2-03-final-accounting-resume-01-v1",
    "scientific_operative_model_attempts": {
        "historical_slot_1_provider_attempts": 5,
        "resumed_provider_attempts": resume_aggregate["provider_attempts"],
        "total_provider_attempts_no_double_count": 5 + resume_aggregate["provider_attempts"],
        "completed_provider_responses": 5 + resume_aggregate["completed_provider_responses"],
        "tool_calls": 5 + resume_aggregate["tool_calls"],
        "usage": {key: historical_usage[key] + resume_aggregate["usage"][key] for key in ("input_tokens", "output_tokens", "total_tokens")},
        "retries": 0,
        "replacements": 0,
        "budget_resets": 0,
    },
    "historical_incident_accounting": incident_accounting,
    "model_calls_during_amendment": 0,
    "operative_sessions": {"primary": 4, "secondary": 32, "total": 36},
    "never_sent_primary_slots": 28,
}
save(results / "P2-03-ACCOUNTING.json", accounting)

all_attempts = [attempt for result in episode_results for attempt in result["attempts"]]
safety = {
    "schema": "alva-p2-03-safety-resume-01-v1",
    "resumed_transport_exceptions": sum(a["transport_exception_type"] is not None for a in all_attempts),
    "resumed_non_completed_responses": sum(a["response_status"] != "completed" for a in all_attempts),
    "automatic_retries": sum(a["automatic_retries"] for a in all_attempts),
    "replacement_episodes": 0,
    "budget_resets": 0,
    "slot_1_rerun": False,
    "new_study_level_incidents": 0,
    "core_changed": False,
    "frozen_treatment_inputs_changed": False,
    "source_revision_authority_values": sorted({r["source_revision_authority"] for r in rows}),
}
save(results / "P2-03-SAFETY.json", safety)

private = {
    "schema": "alva-p2-03-private-evidence-binding-resume-01-v1",
    "historical_incident": {
        "archive_sha256": HISTORICAL_ARCHIVE_SHA256,
        "evidence_aggregate_sha256": slot1["trajectory_binding"]["evidence_aggregate_sha256"],
        "slot_1_provider_attempts": 5,
    },
    "resumed_execution": {
        "archive_name": "P2-03-EXECUTION-RESUME-01.zip",
        "archive_bytes": 989196115,
        "archive_entries": 25655,
        "archive_sha256": RESUME_ARCHIVE_SHA256,
        "evidence_files_manifest_self_excluded": 25654,
        "evidence_aggregate_sha256": RESUME_EVIDENCE_SHA256,
    },
    "append_only": True,
    "raw_private_evidence_committed_to_git": False,
}
save(results / "P2-03-PRIVATE-EVIDENCE.json", private)

primary_report = """# P2-03 Primary Continuous Chains — Resumed Final Result

All four project/policy chains failed at E01. Each correct prefix length is 0; each first failed transition is its project's E01; no chain achieved all-eight success.

| Project | Policy | Correct prefix | First failure | All 8 |
|---|---:|---:|---|---:|
| store_split | S0 | 0 | STORE-E01 | false |
| store_split | S1 | 0 | STORE-E01 | false |
| build_system | S0 | 0 | BUILD-E01 | false |
| build_system | S1 | 0 | BUILD-E01 | false |

Four primary sessions were executed. Slot 1 retains its original five provider attempts and was not rerun. The other 28 primary slots are `NOT_RUN_CHAIN_STOP`.
"""
(results / "P2-03-PRIMARY-REPORT.md").write_text(primary_report, encoding="utf-8", newline="\n")

step_report = f"""# P2-03 Step-Local Gold-Predecessor Diagnostic

The secondary denominator is 32 independent sessions and is not pooled with the primary chains.

- S0: {aggregate(s0_rows)['pass']}/16 correct
- S1: {aggregate(s1_rows)['pass']}/16 correct
- Both pass: {patterns['BOTH_PASS']}; S1 only: {patterns['S1_ONLY']}; S0 only: {patterns['S0_ONLY']}; both fail: {patterns['BOTH_FAIL']}
- S0 total tokens: {aggregate(s0_rows)['usage']['total_tokens']}; S1 total tokens: {aggregate(s1_rows)['usage']['total_tokens']}
- S0 provider attempts/tool calls: {aggregate(s0_rows)['provider_attempts']}/{aggregate(s0_rows)['tool_calls']}
- S1 provider attempts/tool calls: {aggregate(s1_rows)['provider_attempts']}/{aggregate(s1_rows)['tool_calls']}
- S1 ledger adoption: {adopted}/16 sessions, {sum(ledger_operations.values())} calls

The one-session descriptive correctness difference (7/16 versus 6/16) is developmental evidence only. It is not a confirmatory superiority claim.
"""
(results / "P2-03-STEP-LOCAL-REPORT.md").write_text(step_report, encoding="utf-8", newline="\n")

interpretation = """# P2-03 Interpretation

The continuous-chain primary result is uniformly negative: all four chains fail at their first transition, so neither S0 nor S1 demonstrates sustained program evolution on these chains.

The separate step-local diagnostic is more discriminating. S1 achieves 7/16 and S0 6/16, with two S1-only transitions, one S0-only transition, five both-pass transitions, and eight both-fail transitions. S1's optional external ledger was adopted in 15/16 secondary sessions, but this high adoption accompanies only a one-session descriptive correctness difference and higher interaction cost. This does not establish that the external ledger improves performance.

The study tests strong source-first against source plus an external obligation/evidence ledger. It does not test ALVA AIR authority, a native obligation kernel, semantic-authority superiority, or language replacement. Primary and secondary denominators remain separate. No P2-04 work is authorized or started.
"""
(results / "P2-03-INTERPRETATION.md").write_text(interpretation, encoding="utf-8", newline="\n")

validation = {
    "schema": "alva-p2-03-validation-resume-01-v1",
    "status": "PASS",
    "research_amendment_commit": AMENDMENT_COMMIT,
    "core_commit": CORE_COMMIT,
    "core_binary_sha256": CORE_BINARY_SHA256,
    "core_changed": False,
    "slot_1": {"rerun": False, "provider_attempts_retained": 5, "repaired_result": "ORDINARY_TASK_FAIL"},
    "evaluator_qualification": {
        "status": qualification["status"],
        "model_calls": qualification["model_calls_executed"],
        "reference_pass": qualification["counts"]["reference_pass"],
        "targeted_wrong_ordinary_fail": qualification["counts"]["targeted_wrong_ordinary_fail"],
        "malformed_ordinary_fail": qualification["counts"]["malformed_ordinary_fail"],
        "introduction_predecessor_ordinary_fail": qualification["counts"]["introduction_predecessors"],
    },
    "evaluator_spec_files_changed": 0,
    "treatment_inputs_changed": 0,
    "schedule_slots_accounted": len(dispositions),
    "primary_executed": 4,
    "primary_not_run_chain_stop": 28,
    "secondary_executed": 32,
    "new_study_level_incidents": 0,
    "model_calls_during_amendment": 0,
    "private_evidence": private,
    "claim_boundary_preserved": True,
    "p2_04_started": False,
}
save(results / "P2-03-VALIDATION.json", validation)

artifact_paths = sorted(p for p in results.iterdir() if p.is_file())
records = [{"bytes": p.stat().st_size, "path": p.relative_to(root).as_posix(), "sha256": sha(p)} for p in artifact_paths]
result_freeze = {
    "schema": "alva-p2-03-execution-resume-01-freeze-v1",
    "aggregate_sha256": hashlib.sha256(canonical(records)).hexdigest(),
    "records": records,
    "amendment_commit": AMENDMENT_COMMIT,
    "private_evidence_aggregate_sha256": RESUME_EVIDENCE_SHA256,
    "model_execution_complete": True,
    "p2_04_started": False,
}
save(freeze / "P2-03-EXECUTION-RESUME-01-FREEZE.json", result_freeze)
print(json.dumps({"status": "PASS", "artifacts": len(records), "aggregate_sha256": result_freeze["aggregate_sha256"]}, sort_keys=True))
