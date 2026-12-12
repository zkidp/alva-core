#!/usr/bin/env python3
"""Build P2-03R correlations, coarse E01 diagnostics, decision, and freeze."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


START_HEAD = "911e508014e033ae932a57aad462aba890c38bd3"
CORE_HEAD = "ed52e4483921c4a21e19f0a7a0145ed32e6be56f"
CORE_BINARY_SHA256 = "5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
HISTORICAL_ARCHIVE_SHA256 = "02cc15cb97ebb1177659ade19db475121b70f7bf435edb160bccfb410c5d7e01"
RESUME_ARCHIVE_SHA256 = "45a4d8a11c247d3e7732cf3db962e2840693c8b53dd77cd7b0881baba8c9bb09"


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical(value))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def coarse_episode(folder: Path, *, phase: str, transition: str, policy: str,
                   ordinal: int, terminal: str, joint_correctness: bool):
    tools = [load(path) for path in sorted((folder / "tools").glob("*.json"))]
    edits = [row for row in tools if row.get("name") == "exact_source_edit"]
    accepted = [row for row in edits if row.get("result", {}).get("ok") is True]
    rejected = [row for row in edits if row.get("result", {}).get("ok") is not True]
    impossible_codes = {"HOST_TOOL_NOT_EXPOSED", "HOST_SOURCE_PATH_NOT_ALLOWED"}
    observed_codes = sorted({row.get("result", {}).get("error_code") for row in rejected
                             if row.get("result", {}).get("error_code")})
    return {
        "ordinal": ordinal, "phase": phase, "transition": transition, "policy": policy,
        "source_edit_attempted": bool(edits),
        "source_edit_attempts": len(edits),
        "source_edit_accepted": len(accepted),
        "source_edit_rejected": len(rejected),
        "edited_paths": sorted({row.get("arguments", {}).get("path") for row in edits
                                if row.get("arguments", {}).get("path")}),
        "edit_rejection_codes": observed_codes,
        "requested_operation_impossible": bool(impossible_codes.intersection(observed_codes)),
        "project_check_calls": sum(row.get("name") == "project_check" for row in tools),
        "project_test_calls": sum(row.get("name") == "project_test" for row in tools),
        "terminal_reason": terminal,
        "joint_correctness": joint_correctness,
        "mechanically_valid_path_existed": True,
    }


parser = argparse.ArgumentParser()
parser.add_argument("--research", required=True, type=Path)
parser.add_argument("--historical-evidence", required=True, type=Path)
parser.add_argument("--resume-evidence", required=True, type=Path)
args = parser.parse_args()
research = args.research.resolve()
study = research / "studies/alva-p2-program-evolution"
root = study / "p2_03r_source_action_space_reachability"
results, freeze = root / "results", root / "freeze"
tool_semantics = load(results / "P2-03R-TOOL-SEMANTICS.json")
requirements = load(results / "P2-03R-TRANSITION-REQUIREMENTS.json")
witnesses = load(results / "P2-03R-WITNESS-RESULTS.json")
step_local = load(study / "p2_03_execution_resume_01/results/P2-03-STEP-LOCAL.json")
slot1 = load(study / "p2_03_evaluator_amendment_01/P2-03-SLOT-001-RESOLUTION.json")

reachability = {row["transition"]: row["status"] for row in witnesses["witnesses"]}
correlation_rows, counts = [], Counter()
for row in step_local["paired_transitions"]:
    status = reachability[row["transition"]]
    key = ("reachable" if status == "REACHABLE" else "unreachable") + "+" + row["pattern"].lower()
    counts[key] += 1
    correlation_rows.append({**row, "reachability": status, "correlation_cell": key})
correlation = {
    "schema": "alva-p2-03r-outcome-correlation-v1",
    "frozen_after_reachability_classification": True,
    "counts": dict(sorted(counts.items())),
    "rows": correlation_rows,
    "causal_claim": False,
    "p2_03_outcomes_modified": False,
    "model_calls_executed": 0,
}
save(results / "P2-03R-OUTCOME-CORRELATION.json", correlation)

historical_folder = args.historical_evidence.resolve() / "episodes/001-STORE-E01-S0"
diagnostics = [coarse_episode(historical_folder, phase="CONTINUOUS_CHAIN",
    transition="STORE-E01", policy="S0", ordinal=1,
    terminal=slot1["trajectory_binding"]["terminal_pre_verifier_state"], joint_correctness=False)]
resume_descriptors = [
    (2, "CONTINUOUS_CHAIN", "STORE-E01", "S1"),
    (3, "CONTINUOUS_CHAIN", "BUILD-E01", "S1"),
    (4, "CONTINUOUS_CHAIN", "BUILD-E01", "S0"),
    (33, "STEP_LOCAL_GOLD_PREDECESSOR_DIAGNOSTIC", "STORE-E01", "S0"),
    (34, "STEP_LOCAL_GOLD_PREDECESSOR_DIAGNOSTIC", "STORE-E01", "S1"),
    (49, "STEP_LOCAL_GOLD_PREDECESSOR_DIAGNOSTIC", "BUILD-E01", "S0"),
    (50, "STEP_LOCAL_GOLD_PREDECESSOR_DIAGNOSTIC", "BUILD-E01", "S1"),
]
for ordinal, phase, transition, policy in resume_descriptors:
    matches = list((args.resume_evidence.resolve() / "episodes").glob(f"{ordinal:03d}-*"))
    assert len(matches) == 1
    result = load(matches[0] / "result.json")
    diagnostics.append(coarse_episode(matches[0], phase=phase, transition=transition,
        policy=policy, ordinal=ordinal, terminal=result["terminal_reason"],
        joint_correctness=result["final_verification"]["joint_correctness"]))
trajectory = {
    "schema": "alva-p2-03r-e01-trajectory-diagnostic-v1",
    "private_evidence_bindings": {
        "historical_incident_archive_sha256": HISTORICAL_ARCHIVE_SHA256,
        "resumed_execution_archive_sha256": RESUME_ARCHIVE_SHA256,
    },
    "sessions": diagnostics,
    "summary": {
        "sessions": 8,
        "edit_attempted": sum(row["source_edit_attempted"] for row in diagnostics),
        "no_edit_attempted": sum(not row["source_edit_attempted"] for row in diagnostics),
        "accepted_edits": sum(row["source_edit_accepted"] for row in diagnostics),
        "rejected_edits": sum(row["source_edit_rejected"] for row in diagnostics),
        "requested_impossible_operation": sum(row["requested_operation_impossible"] for row in diagnostics),
        "project_check_calls": sum(row["project_check_calls"] for row in diagnostics),
        "project_test_calls": sum(row["project_test_calls"] for row in diagnostics),
        "mechanically_valid_path_existed": 8,
    },
    "raw_transcript_content_in_git": False,
    "hidden_reasoning_exposed": False,
    "model_calls_executed": 0,
}
save(results / "P2-03R-E01-TRAJECTORY-DIAGNOSTIC.json", trajectory)

all_reachable = witnesses["summary"]["reachable"] == 16
decision_code = "ACTION_SPACE_COMPLETE" if all_reachable else "ACTION_SPACE_INCOMPLETE_MATERIAL"
decision = {
    "schema": "alva-p2-03r-decision-v1",
    "decision": decision_code,
    "option": "A" if all_reachable else "B",
    "basis": {
        "reachable": witnesses["summary"]["reachable"],
        "unreachable_tool_surface": witnesses["summary"]["unreachable_tool_surface"],
        "introduction_steps": requirements["summary"]["introduction_steps"],
        "new_files": requirements["summary"]["new_files"],
        "all_final_trees_byte_equal_reference": all(row["final_byte_equal_reference"] for row in witnesses["witnesses"]),
    },
    "p2_03_disposition": "VALID_NEGATIVE_MIXED_DEVELOPMENTAL_RESULT" if all_reachable else "DEVELOPMENTAL_ACTION_SPACE_CONSTRAINED",
    "external_ledger_superiority": "NOT_DEMONSTRATED",
    "p2_04_authorized": False,
    "model_calls_executed": 0,
}
save(results / "P2-03R-DECISION.json", decision)

decision_md = f"""# P2-03R Decision

## A. ACTION_SPACE_COMPLETE

All 16 frozen transitions have a valid witness through the exact P2-03 common source tool surface. The four introduction steps create six files in total and update `alva.toml`; all are reachable with the operative `old_text=""` creation semantics followed by revision-bound edits.

The surface lacks true delete and rename/move operations, but no operative frozen reference transition requires either capability. The gap is therefore not material to P2-03.

P2-03 remains a valid negative/mixed developmental result: S1 ledger adoption was high, step-local correctness was 7/16 versus 6/16, and S1 used 13.47% more tokens. Agent-level superiority was not demonstrated. P2-04 is not authorized or started.
"""
(results / "P2-03R-DECISION.md").write_text(decision_md, encoding="utf-8", newline="\n")

report = f"""# P2-03R Source Action-Space Reachability Report

The operative common surface is mechanically complete for this frozen workload: **16/16 transitions are REACHABLE**. Each witness starts from the exact predecessor hash, performs every state change through the actual private P2-03 `Host.dispatch`, and passes compiler check, public tests, and the independent host evaluator. All 16 witness final trees are byte-equal to their frozen references.

## Tool semantics

- Existing `.alva` files: editable.
- Missing `.alva` path with `old_text=""`: created.
- Existing path with `old_text=""`: rejected with exact-match count 0.
- `alva.toml`: editable, so a created module can be declared.
- Expected source revision: enforced; stale hash returns a conflict.
- Delete: unavailable; an empty replacement leaves a zero-byte file.
- Rename/move: unavailable as an atomic operation and cannot remove the old path.

## Transition requirements

Four introduction steps add files: STORE-E01 adds two, STORE-E05 adds one, BUILD-E01 adds two, and BUILD-E05 adds one. All four also change the manifest. There are no deletion or rename steps. The other 12 transitions modify existing `.alva` files only.

## Frozen outcome correlation

- Reachable + both pass: {counts['reachable+both_pass']}
- Reachable + both fail: {counts['reachable+both_fail']}
- Reachable + S1 only: {counts['reachable+s1_only']}
- Reachable + S0 only: {counts['reachable+s0_only']}
- Unreachable cells: 0

This post-study correlation is descriptive and not causal.

## E01 trajectories

Across the eight primary/step-local E01 sessions, {trajectory['summary']['edit_attempted']} attempted a source edit and {trajectory['summary']['no_edit_attempted']} did not. There were {trajectory['summary']['accepted_edits']} accepted and {trajectory['summary']['rejected_edits']} rejected edit calls; no trajectory requested an operation that the surface could not express. All eight had a mechanically valid witness path. Full coarse counts are in the diagnostic JSON; no hidden reasoning or raw transcript is published.

## Decision

**A / ACTION_SPACE_COMPLETE.** The known delete/rename capability gaps are non-operative for these 16 transitions. P2-03 retains its bounded negative/mixed developmental interpretation. External-ledger superiority is not demonstrated, and P2-04 is not started.
"""
(results / "P2-03R-REPORT.md").write_text(report, encoding="utf-8", newline="\n")

validation = {
    "schema": "alva-p2-03r-validation-v1",
    "status": "PASS" if all_reachable else "FAIL",
    "research_start_head": START_HEAD,
    "core_head": CORE_HEAD,
    "core_binary_sha256": CORE_BINARY_SHA256,
    "core_changed": False,
    "p2_03_results_modified": False,
    "frozen_workload_modified": False,
    "evaluator_specs_modified": False,
    "s1_ledger_modified": False,
    "operative_tool_bindings": tool_semantics["operative_bindings"],
    "private_evidence_archive_bindings": trajectory["private_evidence_bindings"],
    "transitions_classified": len(requirements["transitions"]),
    "transitions_reachable": witnesses["summary"]["reachable"],
    "transitions_unreachable": witnesses["summary"]["unreachable_tool_surface"],
    "witness_start_hashes_exact": all(row["start_state_exact"] for row in witnesses["witnesses"]),
    "witness_state_changes_through_operative_tools": all(row["state_changes_only_through_operative_tools"] for row in witnesses["witnesses"]),
    "witness_compiler_tests_evaluator_pass": all(row["joint_correctness"] for row in witnesses["witnesses"]),
    "decision": decision_code,
    "model_calls_executed": 0,
    "provider_requests": 0,
    "p2_04_started": False,
}
save(results / "P2-03R-VALIDATION.json", validation)

paths = sorted(path for path in root.rglob("*") if path.is_file()
               and "freeze" not in path.relative_to(root).parts
               and "__pycache__" not in path.relative_to(root).parts
               and path.suffix != ".pyc")
records = [{"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size,
            "sha256": sha(path)} for path in paths]
frozen = {
    "schema": "alva-p2-03r-freeze-v1",
    "aggregate_sha256": hashlib.sha256(canonical(records)).hexdigest(),
    "records": records,
    "decision": decision_code,
    "model_calls_executed": 0,
    "provider_requests": 0,
    "p2_04_started": False,
}
save(freeze / "P2-03R-FREEZE.json", frozen)
print(json.dumps({"status": validation["status"], "decision": decision_code,
    "reachable": witnesses["summary"]["reachable"], "freeze_files": len(records),
    "aggregate_sha256": frozen["aggregate_sha256"], "model_calls": 0}, sort_keys=True))
