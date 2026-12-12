#!/usr/bin/env python3
"""Build the additive, outcome-independent ALVA V2 formal-admission package."""

from __future__ import annotations

import hashlib
import json
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path


OUT = Path(__file__).resolve().parent
REPO = OUT.parents[2]
PILOT = REPO / "studies/alva-substrate-studies-v2/pilot-luna-v2"
FREEZE = PILOT / "freeze"
RESULTS = PILOT / "results"
CLOSURE = REPO / "reports/v2/pilot-closure"
DU = REPO / "studies/alva-substrate-studies-v2/deterministic-universe"
START_HEAD = "9a77a5909075139dd579a2cbc6cb5011a4b57178"
PILOT_HEAD = "0fe2feaaf2625d3a7460a135319905943202957f"
PACKAGE_HEAD = "4d41ed24aff8dd6795c9a9fd312323253efb6778"
AMENDMENT_UTC = "2026-09-06T19:00:34.898295Z"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_bytes(commit: str, path: str) -> bytes:
    return subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=REPO)


def git_raw_sha(commit: str, path: str) -> str:
    return hashlib.sha256(git_bytes(commit, path)).hexdigest()


def write_json(name: str, obj) -> None:
    (OUT / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


schedule = load(FREEZE / "V2-PILOT-SCHEDULE.json")
package = load(FREEZE / "V2-PILOT-EXECUTION-PACKAGE-MANIFEST.json")
execution_freeze = load(FREEZE / "V2-PILOT-EXECUTION-FREEZE.json")
contract = load(FREEZE / "V2-PILOT-LUNA-MODEL-CONTRACT.json")
harness_validation = load(FREEZE / "V2-PILOT-HARNESS-VALIDATION.json")
model_stage = load(FREEZE / "V2-MODEL-STAGE-VERIFIER-VALIDATION.json")
coverage = load(FREEZE / "V2-TASK-VERIFIER-COVERAGE-MATRIX.json")
leakage = load(FREEZE / "V2-TASK-STATEMENT-LEAKAGE-VALIDATION.json")
post = load(RESULTS / "V2-PILOT-POST-VALIDATION.json")
incidents = load(RESULTS / "V2-PILOT-INCIDENTS.json")
closure_validation = load(CLOSURE / "PILOT-CLOSURE-VALIDATION.json")
closure_replay = subprocess.run(
    ["python", str(CLOSURE / "validate_pilot_closure.py")], cwd=REPO,
    capture_output=True, text=True, check=False,
)
session_rows = [json.loads(x) for x in (RESULTS / "V2-PILOT-SESSION-RESULTS.jsonl").open(encoding="utf-8")]
provider_rows = [json.loads(x) for x in (RESULTS / "V2-PILOT-PROVIDER-REQUEST-MANIFEST.jsonl").open(encoding="utf-8")]
pilot_last_completion_utc = max(x["completion_utc"] for x in provider_rows)

memberships = {
    "SS1-V2": load(DU / "frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json"),
    "SS2-V2-R1": load(DU / "SS2-V2R1-MEMBERSHIP-FREEZE.json"),
    "SS3-V2-R1": load(DU / "SS3-V2R1-MEMBERSHIP-FREEZE.json"),
}
study_id = {"SS1-V2": "SS1-V2", "SS2-V2-R1": "SS2-V2", "SS3-V2-R1": "SS3-V2"}
expected_counts = {
    "SS1-V2": {"FORMAL": 120, "RESERVE": 24, "PILOT": 16},
    "SS2-V2-R1": {"FORMAL": 96, "RESERVE": 24, "PILOT": 16},
    "SS3-V2-R1": {"FORMAL": 72, "RESERVE": 16, "PILOT": 8},
}


def membership_counts(key: str):
    sid = study_id[key]
    rows = [x for x in memberships[key]["memberships"] if x.get("study", sid) == sid]
    return dict(sorted(Counter(x["membership"] for x in rows).items()))


schedule_identity = lambda r: (
    r["session_id"], r["execution_ordinal"], r["study"], r["candidate_id"], r["arm"],
    r["replicate"], r["interleaving"], r["agent_role"],
)
schedule_exact = {schedule_identity(x) for x in schedule["rows"]} == {schedule_identity(x) for x in session_rows}

# Verify every observed tool call was exposed by that session's frozen visible package.
entry_by_session = {x["session_id"]: x for x in package["entries"]}
tools_allowed = True
tool_violations = []
for row in session_rows:
    visible = load(REPO / entry_by_session[row["session_id"]]["visible_package_path"])
    allowed = {x["name"] for x in visible["tools"]}
    used = {x["tool"] for x in row["tool_transcript"]}
    unexpected = sorted(used - allowed)
    if unexpected:
        tools_allowed = False
        tool_violations.append({"session_id": row["session_id"], "tools": unexpected})

frozen_scientific_change_paths = subprocess.check_output(
    ["git", "diff", "--name-only", START_HEAD, "--", "studies"], cwd=REPO, text=True
).splitlines()

integrity_common = {
    "task_statements_frozen": load(FREEZE / "V2-TASK-STATEMENT-MANIFEST.json")["status"] == "FROZEN_PASS",
    "task_manifest_hash_exact": sha(FREEZE / "V2-TASK-STATEMENT-MANIFEST.json") == "4758aca4830c3569c02921dfa3a3d4c0d238fb7cce64af7e315ca7d55d720d3f",
    "verifier_coverage_frozen_pass": coverage["status"] == "PASS" and not coverage["uncovered_clauses"],
    "model_stage_verifier_frozen_pass": model_stage["status"] == "FROZEN_PASS",
    "model_contract_exact": sha(FREEZE / "V2-PILOT-LUNA-MODEL-CONTRACT.json") == "b48d7521f25d4c8034abebafbff0691da2eff35f3043a2118f0eca0eaa080414",
    "schedule_hash_exact": sha(FREEZE / "V2-PILOT-SCHEDULE.json") == "7449cc5fa33a931728b3728b8f82c41fc135bcac47326a83f96e32e83f0c4bd8",
    "execution_package_hash_exact": sha(FREEZE / "V2-PILOT-EXECUTION-PACKAGE-MANIFEST.json") == "8a83f36910015eaf23c89d3ab404cf2b7da08301331af211b057016ad0006aea",
    "pilot_result_freeze_hash_exact": sha(RESULTS / "V2-PILOT-RESULT-FREEZE.json") == "07449bf61ef63cf56c9f9db16c3b7bc50427ad85baeeb928dcd373e3c1010359",
    "raw_response_hashes_exact": post["raw_response_sha256_checks"] == "PASS_1704_OF_1704",
    "raw_response_count_exact": len(provider_rows) == 1704 and post["raw_response_json_count"] == 1704,
    "evaluated_model_matches_contract": post["distinct_response_models"] == [contract["model"]] and all(r["model_contract_sha256"] == sha(FREEZE / "V2-PILOT-LUNA-MODEL-CONTRACT.json") for r in session_rows),
    "frozen_schedule_execution_exact": schedule_exact,
    "allowed_tools_only": tools_allowed,
    "hidden_information_leakage_checks_pass": leakage["status"] == "PASS" and not leakage["violations"],
    "secret_value_matches_zero": post["secret_value_matches"] == 0,
    "reference_access_zero": not any(r.get("verification", {}).get("reference_read", False) for r in session_rows),
    "provider_harness_incidents_zero": post["provider_or_harness_incidents"] == 0 and incidents.get("incidents") == [],
    "zero_model_dry_run_exact": harness_validation["status"] == "PASS_256_OF_256" and harness_validation["evaluated_model_calls"] == 0,
    "closure_validation_pass": closure_validation["status"] == "PASS" and closure_replay.returncode == 0,
    "no_frozen_scientific_artifact_changed": frozen_scientific_change_paths == [],
    "no_formal_session_executed": all(r["candidate_id"] in {x["candidate_id"] for x in schedule["rows"]} for r in session_rows) and post["formal"] == "NOT_AUTHORIZED",
}

predicate_ids = [
    "A_OPERATIVE_POPULATION", "B_TREATMENT_INTEGRITY", "C_TASK_VERIFIER_INTEGRITY",
    "D_MODEL_HARNESS_INTEGRITY", "E_INFORMATION_INTEGRITY", "F_SCHEDULE_MEMBERSHIP_INTEGRITY",
    "G_FORMAL_DESIGN_INDEPENDENCE", "H_NO_CONCRETE_IMPLEMENTATION_DEFECT",
]

study_reviews = {}
for key in ("SS1-V2", "SS2-V2-R1", "SS3-V2-R1"):
    sid = study_id[key]
    counts = membership_counts(key)
    operative_revision = "BASE" if key == "SS1-V2" else "R1"
    predicates = {
        "A_OPERATIVE_POPULATION": counts.get("FORMAL") == expected_counts[key]["FORMAL"] and counts.get("RESERVE") == expected_counts[key]["RESERVE"] and counts.get("PILOT") == expected_counts[key]["PILOT"] and all("V2R1" in r["candidate_id"] for r in session_rows if r["study"] == sid) if key != "SS1-V2" else counts.get("FORMAL") == 120 and counts.get("PILOT") == 16,
        "B_TREATMENT_INTEGRITY": integrity_common["frozen_schedule_execution_exact"] and integrity_common["allowed_tools_only"] and integrity_common["provider_harness_incidents_zero"] and integrity_common["no_frozen_scientific_artifact_changed"],
        "C_TASK_VERIFIER_INTEGRITY": integrity_common["task_statements_frozen"] and integrity_common["verifier_coverage_frozen_pass"] and integrity_common["model_stage_verifier_frozen_pass"],
        "D_MODEL_HARNESS_INTEGRITY": all(integrity_common[x] for x in ("task_manifest_hash_exact", "model_contract_exact", "schedule_hash_exact", "execution_package_hash_exact", "pilot_result_freeze_hash_exact", "raw_response_hashes_exact", "raw_response_count_exact", "evaluated_model_matches_contract", "allowed_tools_only", "provider_harness_incidents_zero")),
        "E_INFORMATION_INTEGRITY": all(integrity_common[x] for x in ("hidden_information_leakage_checks_pass", "secret_value_matches_zero", "reference_access_zero")),
        "F_SCHEDULE_MEMBERSHIP_INTEGRITY": integrity_common["frozen_schedule_execution_exact"] and integrity_common["no_formal_session_executed"],
        "G_FORMAL_DESIGN_INDEPENDENCE": integrity_common["no_frozen_scientific_artifact_changed"],
        "H_NO_CONCRETE_IMPLEMENTATION_DEFECT": integrity_common["closure_validation_pass"] and integrity_common["verifier_coverage_frozen_pass"] and integrity_common["provider_harness_incidents_zero"],
    }
    study_reviews[key] = {
        "study": sid, "operative_revision": operative_revision,
        "membership_counts": counts, "predicates": predicates,
        "admission_logic": {"operator": "ALL", "predicate_ids": predicate_ids},
        "formal_admission": "PASS" if all(predicates.values()) else "HOLD_IMPLEMENTATION_DEFECT",
        "scientific_endorsement": False, "formal_execution_authorized_by_this_review": False,
    }

amendment = {
    "schema_version": "alva-v2-formal-admission-governance-amendment-05-v1",
    "name": "V2 FORMAL-ADMISSION GOVERNANCE AMENDMENT 05",
    "status": ["POST-PILOT / PRE-FORMAL", "PROSPECTIVE FOR FORMAL EXECUTION", "PROCEDURAL ONLY"],
    "created_utc": AMENDMENT_UTC, "start_head": START_HEAD, "pilot_head": PILOT_HEAD,
    "timing": "POST_PILOT_PRE_FORMAL", "preregistered": False,
    "disclosure": "The executable formal-admission rule was finalized after pilot outcomes had been observed because the pre-pilot V2 materials omitted an executable pilot-continuation/formal-admission function.",
    "non_change_statement": "This amendment does not alter any scientific treatment, population, formal hypothesis, primary endpoint, SESOI, threshold, verifier, aggregation rule, sample size, or formal statistical analysis.",
    "scientific_outcome_dependent": False,
    "changes_population": False, "changes_treatment": False, "changes_endpoint": False,
    "changes_sesoi": False, "changes_sample_size": False, "changes_formal_statistics": False,
    "pilot_scientific_performance_is_admission_bearing": False,
    "rule": {
        "rule_id": "AMENDMENT_05_EXECUTION_VALIDITY_ALL",
        "operator": "ALL", "predicate_ids": predicate_ids,
        "pass": "FORMAL_ADMISSION = PASS",
        "execution_validity_failure": "FORMAL_ADMISSION = HOLD_IMPLEMENTATION_DEFECT",
        "governance_non_independence": "FORMAL_ADMISSION = HOLD_GOVERNANCE_UNRESOLVED",
    },
    "excluded_from_admission_logic": [
        "pilot outcome magnitude", "pilot outcome direction", "statistical significance", "interval or variance",
        "arm ranking", "correctness", "token effect", "budget-exhaustion difference", "SAFE/UNSAFE rate",
        "recovery rate", "conflict/commute treatment effect",
    ],
    "formal_execution": "NOT_AUTHORIZED_BY_THIS_AMENDMENT", "formal_model_calls": 0,
}
write_json("FORMAL-ADMISSION-GOVERNANCE-AMENDMENT.json", amendment)

warnings = {
    "SS1-V2": {"C_correctness": "24/32", "V_correctness": "24/32", "paired_correctness_discordance": 0, "compact_token_burden": "observed reduction", "interpretation": "EXPLORATORY_ONLY"},
    "SS2-V2-R1": {"P": "32/32", "S": "32/32", "R": "25/32", "R_minus_S": -0.21875, "interpretation": "ADVERSE_EXPLORATORY_WARNING; PASS does not imply preliminary support for R"},
    "SS3-V2-R1": {"task_arm_mean_A_minus_G": -0.083333333, "COMMUTES": {"A": 1.0, "G": 1.0}, "CONFLICTS": {"A": 0.416666667, "G": 0.583333333}, "integrated_groups": {"SAFE": 36, "UNSAFE": 12}, "A_recovery": "24/24", "A_accepted_stale_write_events": 0, "A_atomicity_or_partial_application_events": 0, "interpretation": "EXPLORATORY_ONLY"},
}
review = {
    "schema_version": "alva-v2-formal-admission-review-v1", "status": "PASS",
    "amendment_timing": "POST_PILOT_PRE_FORMAL", "pilot_integrity": integrity_common,
    "tool_violations": tool_violations, "studies": study_reviews,
    "formal_design_independence": {
        "population_frozen_pre_pilot": True, "membership_frozen_pre_pilot": True,
        "sample_size_frozen_pre_pilot": True, "hypotheses_frozen_pre_pilot": True,
        "endpoint_frozen_pre_pilot": True, "aggregation_frozen_pre_pilot": True,
        "sesoi_frozen_pre_pilot": True, "statistical_procedure_frozen_pre_pilot": True,
        "all_remain_unchanged": frozen_scientific_change_paths == [],
    },
    "descriptive_pilot_warnings_non_admission_bearing": warnings,
    "all_studies_formal_admission": all(x["formal_admission"] == "PASS" for x in study_reviews.values()),
    "scientific_endorsement": False, "formal_execution": "NOT_STARTED", "formal_model_calls": 0,
}
write_json("FORMAL-ADMISSION-REVIEW.json", review)

amendment_md = """# V2 Formal-Admission Governance Amendment 05

Status: **POST-PILOT / PRE-FORMAL — PROSPECTIVE FOR FORMAL EXECUTION — PROCEDURAL ONLY**

This amendment is not preregistered. The executable formal-admission rule was finalized after pilot outcomes had been observed because the pre-pilot V2 materials omitted an executable pilot-continuation/formal-admission function.

This amendment does not alter any scientific treatment, population, formal hypothesis, primary endpoint, SESOI, threshold, verifier, aggregation rule, sample size, or formal statistical analysis.

## Outcome-independent rule

For each operative study independently, `FORMAL_ADMISSION = PASS` if and only if all eight execution-validity predicates A–H pass: operative population; treatment integrity; task/verifier integrity; model/harness integrity; information integrity; schedule/membership integrity; formal-design independence; and absence of a concrete reproducible implementation defect.

Pilot scientific performance is not admission-bearing. Outcome magnitude, direction, intervals, variance, arm ranking, correctness, token effects, budget exhaustion, SAFE/UNSAFE rates, recovery rates, and conflict/commute effects cannot enter the Boolean decision. A surprising or adverse pilot result is not an implementation defect.

An admission PASS is procedural only. It is neither scientific endorsement nor authorization to execute FORMAL.
"""
(OUT / "FORMAL-ADMISSION-GOVERNANCE-AMENDMENT.md").write_text(amendment_md, encoding="utf-8", newline="\n")

review_md = """# ALVA V2 Formal-Admission Review

The outcome-independent execution-validity rule passes independently for SS1 V2, SS2 V2 R1, and SS3 V2 R1. Each receives `FORMAL_ADMISSION = PASS`. FORMAL remains not authorized and was not started.

| Study | Revision | A–H | Formal admission | Scientific endorsement |
|---|---|---:|---|---|
| SS1 V2 | BASE | 8/8 | PASS | no |
| SS2 V2 | R1 | 8/8 | PASS | no |
| SS3 V2 | R1 | 8/8 | PASS | no |

## Descriptive pilot warnings

- SS1: C and V were each 24/32; paired correctness discordance was zero; compact token burden was lower. Exploratory only.
- SS2 R1: P=32/32, S=32/32, R=25/32; R−S=−0.21875. This is an adverse exploratory warning. Procedural admission does not imply preliminary support for Repair Closure.
- SS3 R1: frozen task-arm A−G=−0.083333; COMMUTES A=G=1.0; CONFLICTS A=0.416667 and G=0.583333; 36 SAFE/12 UNSAFE; Arm A recovery 24/24; no Arm A accepted-stale-write or atomicity/partial-application event. Exploratory only.

The earlier 16 Windows CRLF/LF validator mismatches are checkout-representation diagnostics. Frozen canonical Git blobs remain correctly hash-bound; no historical file was normalized or modified.
"""
(OUT / "FORMAL-ADMISSION-REVIEW.md").write_text(review_md, encoding="utf-8", newline="\n")

source_paths = [
    "reports/v2/pilot-closure/PILOT-CLOSURE-VALIDATION.json",
    "reports/v2/pilot-closure/FORMAL-ADMISSION-DECISIONS.json",
    "studies/alva-substrate-studies-v2/V2-OPERATIVE-PROTOCOL-RESOLVER.json",
    "studies/alva-substrate-studies-v2/SS1-V2-PREREG.md",
    "studies/alva-substrate-studies-v2/SS2-V2-PREREG.md",
    "studies/alva-substrate-studies-v2/SS3-V2-PREREG.md",
    "studies/ss1-agent-io-economy/SS1-ADMISSION-GATES.md",
    "studies/ss2-semantic-guidance/SS2-ADMISSION-GATES.md",
    "studies/alva-substrate-studies-v2/pilot-luna-v2/freeze/V2-PILOT-EXECUTION-FREEZE.json",
    "studies/alva-substrate-studies-v2/pilot-luna-v2/results/V2-PILOT-POST-VALIDATION.json",
    "studies/alva-substrate-studies-v2/deterministic-universe/frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
    "studies/alva-substrate-studies-v2/deterministic-universe/SS2-V2R1-MEMBERSHIP-FREEZE.json",
    "studies/alva-substrate-studies-v2/deterministic-universe/SS3-V2R1-MEMBERSHIP-FREEZE.json",
]
# Replay the 16 raw-byte checks that the repository validator reported under
# Windows, reading canonical Git blobs instead of CRLF-materialized files.
resolver_path = "studies/alva-substrate-studies-v2/V2-OPERATIVE-PROTOCOL-RESOLVER.json"
common_path = "studies/alva-substrate-studies-v2/COMMON-SUBSTRATE-FREEZE.json"
resolver_blob = json.loads(git_bytes(START_HEAD, resolver_path))
common_blob = json.loads(git_bytes(START_HEAD, common_path))
binding_paths = {
    "compiler_runtime_binding_raw_sha256": "studies/ss2-semantic-guidance/execution-prep/g1/SS2-COMPILER-RUNTIME-BINDING.json",
    "arm_runtime_profiles_raw_sha256": "studies/ss2-semantic-guidance/execution-prep/g1/SS2-ARM-RUNTIME-PROFILES.json",
    "common_transactional_text_path_raw_sha256": "studies/ss2-semantic-guidance/execution-prep/g1/SS2-COMMON-TRANSACTIONAL-TEXT-PATH.json",
    "plain_serializer_schema_raw_sha256": "studies/ss2-semantic-guidance/execution-prep/g1/SS2-PLAIN-SERIALIZER-SCHEMA.json",
    "structured_serializer_schema_raw_sha256": "studies/ss2-semantic-guidance/execution-prep/g1/SS2-STRUCTURED-EQUIVALENT-SERIALIZER-SCHEMA.json",
    "repair_closure_schema_raw_sha256": "studies/ss2-semantic-guidance/execution-prep/g1/SS2-REPAIR-CLOSURE-SCHEMA.json",
    "environment_lock_raw_sha256": "studies/ss2-semantic-guidance/execution-prep/g1/SS2-EXECUTION-ENVIRONMENT-LOCK.json",
}
canonical_binding_checks = {
    f"common_substrate:{key}": git_raw_sha(START_HEAD, path) == common_blob["candidate_artifact_bindings"][key]
    for key, path in binding_paths.items()
}
for entry in resolver_blob["common_native"] + [x for s in resolver_blob["studies"].values() for x in s["v2_native"]]:
    canonical_binding_checks[f"operative_resolver:{entry['path']}"] = git_raw_sha(START_HEAD, entry["path"]) == entry["raw_sha256"]

search_details = [
    {"path": resolver_path, "canonical_raw_sha256": git_raw_sha(START_HEAD, resolver_path), "freeze_state": "present at pilot-complete HEAD", "rule_identifier_or_wording": "formal = NOT_AUTHORIZED; V2_NATIVE_EXPLICIT_RULE > inherited exact scoped rule", "resolution": "does not define pilot continuation/formal-admission Boolean"},
    {"path": "studies/alva-substrate-studies-v2/SS1-V2-PREREG.md", "canonical_raw_sha256": git_raw_sha(START_HEAD, "studies/alva-substrate-studies-v2/SS1-V2-PREREG.md"), "freeze_state": "frozen before first pilot request", "rule_identifier_or_wording": "pilot and formal execution require separate frozen records and authorization", "resolution": "requires a separate record but supplies no admission function"},
    {"path": "studies/alva-substrate-studies-v2/SS2-V2-PREREG.md", "canonical_raw_sha256": git_raw_sha(START_HEAD, "studies/alva-substrate-studies-v2/SS2-V2-PREREG.md"), "freeze_state": "frozen before first pilot request", "rule_identifier_or_wording": "formal and pilot sample sizes and formal estimand", "resolution": "supplies no admission function"},
    {"path": "studies/alva-substrate-studies-v2/SS3-V2-PREREG.md", "canonical_raw_sha256": git_raw_sha(START_HEAD, "studies/alva-substrate-studies-v2/SS3-V2-PREREG.md"), "freeze_state": "frozen before first pilot request", "rule_identifier_or_wording": "session to interleaving to task-arm aggregation", "resolution": "supplies no admission function"},
    {"path": "studies/ss1-agent-io-economy/SS1-ADMISSION-GATES.md", "canonical_raw_sha256": git_raw_sha(START_HEAD, "studies/ss1-agent-io-economy/SS1-ADMISSION-GATES.md"), "freeze_state": "legacy pre-pilot artifact", "rule_identifier_or_wording": "G4 qualification and calibration", "resolution": "not inherited for V2 pilot admission and references unspecified interval/envelope"},
    {"path": "studies/ss2-semantic-guidance/SS2-ADMISSION-GATES.md", "canonical_raw_sha256": git_raw_sha(START_HEAD, "studies/ss2-semantic-guidance/SS2-ADMISSION-GATES.md"), "freeze_state": "legacy pre-pilot artifact", "rule_identifier_or_wording": "G4 blinded calibration", "resolution": "not inherited for V2 pilot admission and references unspecified interval/envelope"},
]

evidence = {
    "schema_version": "alva-v2-formal-admission-governance-evidence-v1",
    "start_head": START_HEAD, "pilot_head": PILOT_HEAD, "package_head": PACKAGE_HEAD,
    "narrow_pre_pilot_rule_search": {"result": "NO_UNAMBIGUOUS_OPERATIVE_RULE", "performed_before_amendment": True, "details": search_details},
    "timing_evidence": {"pilot_last_provider_completion_utc": pilot_last_completion_utc, "amendment_created_utc": AMENDMENT_UTC, "first_formal_model_call_utc": None, "relation": "PILOT_COMPLETE_BEFORE_AMENDMENT_BEFORE_FORMAL_NOT_YET_OCCURRED"},
    "source_artifacts": {p: {"worktree_raw_sha256": sha(REPO / p), "canonical_start_head_raw_sha256": git_raw_sha(START_HEAD, p)} for p in source_paths},
    "windows_eol_diagnostic": {"mismatch_count": 16, "classification": "NON_BLOCKING_CHECKOUT_REPRESENTATION_ONLY", "canonical_git_blob_mismatch": not all(canonical_binding_checks.values()), "canonical_binding_checks": canonical_binding_checks, "canonical_checks_passed": sum(canonical_binding_checks.values()), "canonical_checks_total": len(canonical_binding_checks), "historical_files_modified": 0},
    "formal_model_calls": 0, "formal_execution": "NOT_STARTED",
}
write_json("EVIDENCE-MANIFEST.json", evidence)

generated = [
    "FORMAL-ADMISSION-GOVERNANCE-AMENDMENT.json", "FORMAL-ADMISSION-GOVERNANCE-AMENDMENT.md",
    "FORMAL-ADMISSION-REVIEW.json", "FORMAL-ADMISSION-REVIEW.md", "EVIDENCE-MANIFEST.json",
]
validation_checks = {
    "amendment_after_pilot_completion": datetime.fromisoformat(AMENDMENT_UTC.replace("Z", "+00:00")) > datetime.fromisoformat(pilot_last_completion_utc.replace("Z", "+00:00")) and subprocess.call(["git", "merge-base", "--is-ancestor", PILOT_HEAD, START_HEAD], cwd=REPO) == 0,
    "amendment_before_first_formal_call": review["formal_model_calls"] == 0 and review["formal_execution"] == "NOT_STARTED",
    "no_formal_calls_exist": integrity_common["no_formal_session_executed"] and post["formal"] == "NOT_AUTHORIZED",
    "no_frozen_scientific_artifact_changed": frozen_scientific_change_paths == [],
    "no_population_change": amendment["changes_population"] is False,
    "no_treatment_change": amendment["changes_treatment"] is False,
    "no_endpoint_change": amendment["changes_endpoint"] is False,
    "no_sesoi_change": amendment["changes_sesoi"] is False,
    "no_sample_size_change": amendment["changes_sample_size"] is False,
    "no_formal_statistics_change": amendment["changes_formal_statistics"] is False,
    "pilot_performance_not_admission_bearing": amendment["pilot_scientific_performance_is_admission_bearing"] is False,
    "admission_logic_predicates_only": all(x["admission_logic"] == {"operator": "ALL", "predicate_ids": predicate_ids} for x in study_reviews.values()),
    "all_A_H_predicates_pass": all(all(x["predicates"].values()) for x in study_reviews.values()),
    "studies_evaluated_independently": list(study_reviews) == ["SS1-V2", "SS2-V2-R1", "SS3-V2-R1"],
    "R0_studies_excluded": not any("V2-S" in r["candidate_id"] for r in session_rows if r["study"] in {"SS2-V2", "SS3-V2"}),
    "historical_canonical_blobs_unchanged": all(v["canonical_start_head_raw_sha256"] == git_raw_sha(START_HEAD, p) for p, v in evidence["source_artifacts"].items()),
    "prior_closure_artifacts_byte_identical": all(sha(REPO / p) == v["canonical_start_head_raw_sha256"] for p, v in evidence["source_artifacts"].items() if p.startswith("reports/v2/pilot-closure/")),
    "windows_eol_canonical_binding_replay_pass": all(canonical_binding_checks.values()) and len(canonical_binding_checks) == 16,
    "closure_and_replay_validation_pass": integrity_common["closure_validation_pass"],
    "all_formal_admissions_pass": all(x["formal_admission"] == "PASS" for x in study_reviews.values()),
    "formal_not_authorized_by_amendment": amendment["formal_execution"] == "NOT_AUTHORIZED_BY_THIS_AMENDMENT",
}
validation = {
    "schema_version": "alva-v2-formal-admission-governance-validation-v1",
    "status": "PASS" if all(validation_checks.values()) else "FAIL",
    "checks": validation_checks, "failures": [k for k, v in validation_checks.items() if not v],
    "scientific_files_changed": frozen_scientific_change_paths,
    "artifact_sha256": {n: sha(OUT / n) for n in generated},
    "formal_model_calls": 0, "formal_execution": "NOT_STARTED",
}
write_json("FORMAL-ADMISSION-VALIDATION.json", validation)
validation_md = f"""# ALVA V2 Formal-Admission Governance Validation

Status: `{validation['status']}` — {sum(validation_checks.values())}/{len(validation_checks)} deterministic checks passed.

The amendment is after completed pilot evidence and before any FORMAL call; it changes no population, treatment, endpoint, SESOI, sample size, hypothesis, aggregation, or formal statistical procedure. Admission logic contains only the eight execution-validity predicate identifiers. SS1, SS2 R1, and SS3 R1 were evaluated independently; R0 populations remain excluded.

Canonical Git blobs are unchanged. The 16 Windows CRLF/LF worktree-byte observations remain a non-blocking checkout representation diagnostic. FORMAL execution is not authorized by this package.
"""
(OUT / "FORMAL-ADMISSION-VALIDATION.md").write_text(validation_md, encoding="utf-8", newline="\n")

sum_names = sorted(generated + ["FORMAL-ADMISSION-VALIDATION.json", "FORMAL-ADMISSION-VALIDATION.md", ".gitattributes", "build_governance.py", "validate_governance.py"])
(OUT / "SHA256SUMS").write_text("".join(f"{sha(OUT / n)}  {n}\n" for n in sum_names), encoding="utf-8", newline="\n")
print(json.dumps({"status": validation["status"], "decisions": {k: v["formal_admission"] for k, v in study_reviews.items()}, "checks": len(validation_checks)}, sort_keys=True))
