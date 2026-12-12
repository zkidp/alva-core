#!/usr/bin/env python3
"""Fail-closed validation of SS2 G3 mechanical provisioning."""

import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
STRATA = [
    ("EFP", "effect_propagation"), ("SIG", "signature_evolution"),
    ("API", "cross_module_api_update"), ("CON", "contract_propagation"),
    ("RND", "rename_plus_dependent_change"), ("MSI", "multi_site_state_invariant"),
    ("CCC", "caller_callee_coordination"), ("MIX", "mixed_coordination"),
]
ROLES = {"AUTHOR_A": "SS2-HUMAN-A-001", "AUTHOR_B": "SS2-HUMAN-B-001", "REVIEWER_C": "SS2-HUMAN-C-001"}
FORBIDDEN_MEMBERSHIPS = {"FORMAL", "RESERVE", "PILOT_ONLY", "RETIRED"}
MIO_ALLOWED = {"candidate_program_state", "frozen_compiler", "AIR_program_graph", "dependency_graph", "type_graph", "effect_graph", "contract_graph"}
MIO_FORBIDDEN = {"reference_solution", "task_correctness_oracle", "verifier", "wrong_variants", "gold_completion_state", "task_hidden_structure", "model_outcomes", "arm_labels", "schedule_seed", "repair_closure_output"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(relative: str) -> dict:
    return json.loads((HERE / relative).read_text(encoding="utf-8"))


def main() -> int:
    failures: list[str] = []
    freeze = load("SS2-G3-PROVISIONING-FREEZE.json")
    for relative, expected in freeze.get("artifact_raw_sha256", {}).items():
        path = HERE / relative
        if not path.is_file() or sha(path) != expected:
            failures.append(f"artifact_hash:{relative}")
    if freeze.get("status") != "FROZEN_PASS":
        failures.append("freeze_status")

    registry = load("CANDIDATE-SLOT-REGISTRY.json")
    candidates = registry.get("candidates", [])
    expected_ids = [f"SS2-{code}-{number:03d}" for code, _ in STRATA for number in range(1, 19)]
    ids = [item.get("candidate_id") for item in candidates]
    if ids != expected_ids or len(set(ids)) != 144:
        failures.append("candidate_identity_or_order")
    counts = Counter(item.get("stratum") for item in candidates)
    if counts != Counter({name: 18 for _, name in STRATA}):
        failures.append("stratum_quota")
    if registry.get("candidate_scientific_content") != 0 or any(item.get("content_state") != "EMPTY" for item in candidates):
        failures.append("candidate_content_nonzero")
    if any(item.get("membership") in FORBIDDEN_MEMBERSHIPS for item in candidates):
        failures.append("premature_membership_assignment")
    if any(item.get("membership") != "UNASSIGNED_PREQUALIFICATION" for item in candidates):
        failures.append("membership_not_unassigned")

    identity = load("HUMAN-EXECUTION-IDENTITY-BINDING.json")
    bindings = {item.get("role"): item.get("anonymous_execution_id") for item in identity.get("roles", [])}
    if bindings != ROLES or len(set(bindings.values())) != 3 or identity.get("same_identity_multiple_roles") is not False:
        failures.append("identity_labels")
    if identity.get("status") != "PENDING_PRIVATE_LEDGER_CONFIRMATION" or identity.get("private_human_bindings_confirmed") != 0:
        failures.append("identity_claim_boundary")

    role_provisioning = load("ROLE-PROVISIONING.json")
    if role_provisioning.get("candidate_scientific_content") != 0 or role_provisioning.get("model_calls") != 0:
        failures.append("role_provisioning_content")
    if not role_provisioning.get("reviewer_repair_forbidden") or not role_provisioning.get("evaluated_model_scientific_assistance_forbidden"):
        failures.append("role_provisioning_guards")

    manifest_path = HERE / "ALLOWED-INPUT-MANIFEST.json"
    manifest = load("ALLOWED-INPUT-MANIFEST.json")
    manifest_sha = sha(manifest_path)
    if manifest.get("status") != "FROZEN" or manifest.get("candidate_scientific_content") != 0 or manifest.get("model_calls") != 0:
        failures.append("allowed_input_manifest")
    author_a_text = json.dumps(manifest.get("roles", {}).get("AUTHOR_A", {}))
    for forbidden in ("arm identity", "Mechanical Impact Oracle", "Task Correctness Oracle", "reference", "verifier", "schedule seed"):
        if forbidden not in author_a_text:
            failures.append(f"author_a_boundary:{forbidden}")
    author_b = manifest.get("roles", {}).get("AUTHOR_B", {})
    if author_b.get("conditional_allowed") != ["same-candidate frozen Author-A output only"] or author_b.get("evaluated_model_assistance") != "DENY":
        failures.append("author_b_boundary")
    reviewer = manifest.get("roles", {}).get("REVIEWER_C", {})
    if reviewer.get("repair_failed_candidates") != "DENY":
        failures.append("reviewer_repair_boundary")

    signed = 0
    for role, logical_id in ROLES.items():
        attestation = load(f"attestations/PRE-AUTHORING-{role}.json")
        if attestation.get("role") != role or attestation.get("anonymous_execution_id") != logical_id or attestation.get("allowed_input_manifest_sha256") != manifest_sha:
            failures.append(f"attestation_binding:{role}")
        if attestation.get("status") == "SIGNED_FROZEN":
            signed += 1
        if not (attestation.get("status") == "UNSIGNED_TEMPLATE" and attestation.get("distinct_human_attestation") is False and attestation.get("forbidden_input_attestation") is None and attestation.get("signed_at_utc") is None):
            failures.append(f"premature_attestation:{role}")

    mio_manifest = load("MECHANICAL-IMPACT-ORACLE-ALLOWED-INPUT-MANIFEST.json")
    if mio_manifest.get("status") != "FROZEN_DENY_BY_DEFAULT" or set(mio_manifest.get("allowed_inputs", [])) != MIO_ALLOWED or set(mio_manifest.get("forbidden_inputs", [])) != MIO_FORBIDDEN:
        failures.append("mio_input_closure")
    if mio_manifest.get("network") != "DENY" or mio_manifest.get("mutation") != "DENY" or not mio_manifest.get("access_log_required"):
        failures.append("mio_deny_by_default")
    pipeline = load("MECHANICAL-IMPACT-ORACLE-PIPELINE.json")
    for key in ("generator", "compiler_binding", "oracle_schema", "allowed_input_manifest"):
        source = pipeline.get(key, {})
        path = STUDY / source.get("path", "")
        if not path.is_file() or sha(path) != source.get("raw_sha256"):
            failures.append(f"mio_pipeline_binding:{key}")
    if pipeline.get("candidate_executions") != 0 or not pipeline.get("independent_from_repair_closure_generator"):
        failures.append("mio_pipeline_state")
    mio_generator_text = (HERE / "generate_mechanical_impact_oracle.py").read_text(encoding="utf-8")
    for prohibited_cli in ("--reference", "--task-correctness-oracle", "--verifier", "--wrong-variants", "--outcomes", "--arm", "--seed", "--repair-closure"):
        if prohibited_cli in mio_generator_text:
            failures.append(f"mio_generator_forbidden_interface:{prohibited_cli}")

    fidelity_schema = load("schemas/REPAIR-CLOSURE-FIDELITY-RECORD.schema.json")
    metrics_required = set(fidelity_schema["properties"]["metrics"]["required"])
    if metrics_required != {"recall", "precision", "false_positive_count", "compiler_evidence_validity", "forbidden_access_count"}:
        failures.append("fidelity_metric_schema")
    evaluator_text = (HERE / "evaluate_repair_closure_fidelity.py").read_text(encoding="utf-8")
    for contract in ("recall == 1.0", "precision >= 0.75", "false_positives <= 2", "forbidden_access_count == 0", "bool(m)"):
        if contract not in evaluator_text:
            failures.append(f"fidelity_evaluator_contract:{contract}")
    if any(path.name.startswith("SS2-") and path.is_dir() for path in HERE.iterdir()):
        failures.append("candidate_directories_present")

    reviewer_schema = load("schemas/HUMAN-REVIEWER-C-CANDIDATE.schema.json")
    required_checks = set(reviewer_schema["properties"]["checks"]["required"])
    expected_checks = {"determinacy", "fixture_validity", "reference_validity", "verifier_validity", "task_correctness_oracle_validity", "mechanical_impact_oracle_validity", "repair_closure_fidelity", "plain_structured_serializer_equivalence", "substrate_equality", "coordination_task_eligibility", "floor_ceiling_risk", "freshness_historical_exclusion"}
    if required_checks != expected_checks or reviewer_schema["properties"]["treatment_blind"].get("const") is not True:
        failures.append("reviewer_c_schema")

    ordering = load("ROLE-ORDERING-FREEZE.json")
    if not ordering.get("predecessor_freeze_required") or not ordering.get("reviewer_repair_forbidden") or not ordering.get("membership_before_qualification_forbidden"):
        failures.append("role_ordering")
    freshness = load("FRESHNESS-AND-HISTORICAL-EXCLUSION.json")
    if freshness.get("candidate_scientific_content") != 0 or freshness.get("human_freshness_attestation") != "PENDING":
        failures.append("freshness_boundary")
    status = load("G3-PROVISIONING-STATUS.json")
    if status.get("candidate_scientific_content") != 0 or status.get("model_calls") != 0 or status.get("human_scientific_role_execution") != "NOT_STARTED":
        failures.append("provisioning_status")
    if status.get("SS2_G2_PER_CANDIDATE_FIDELITY") != "PENDING_G3_CONTENT" or status.get("SS2_G2_OVERALL") != "OPEN":
        failures.append("g2_boundary")
    if status.get("pilot") != "NOT_AUTHORIZED" or status.get("formal") != "NOT_AUTHORIZED":
        failures.append("execution_boundary")

    result = {
        "schema_version": "ss2-g3-mechanical-provisioning-validation-v1",
        "SS2_G3_MECHANICAL_PROVISIONING": "FROZEN_PASS" if not failures else "HOLD_SS2_G3_MECHANICAL_PROVISIONING_INVALID",
        "candidate_slots": len(candidates), "per_stratum": dict(sorted(counts.items())),
        "candidate_scientific_content": registry.get("candidate_scientific_content"),
        "anonymous_logical_ids": len(bindings), "private_human_bindings_confirmed": identity.get("private_human_bindings_confirmed"), "signed_attestations": signed,
        "human_scientific_role_execution": "NOT_STARTED", "SS2_G2_PER_CANDIDATE_FIDELITY": "PENDING_G3_CONTENT", "SS2_G2_OVERALL": "OPEN",
        "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED", "model_calls": 0,
        "passed": 1 if not failures else 0, "failure_count": len(failures), "failures": failures,
    }
    (HERE / "SS2-G3-PROVISIONING-VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
