#!/usr/bin/env python3
"""Generate SS2 G3 mechanical provisioning without scientific content."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
ROLES = {
    "AUTHOR_A": "SS2-HUMAN-A-001",
    "AUTHOR_B": "SS2-HUMAN-B-001",
    "REVIEWER_C": "SS2-HUMAN-C-001",
}
STRATA = [
    ("EFP", "effect_propagation"),
    ("SIG", "signature_evolution"),
    ("API", "cross_module_api_update"),
    ("CON", "contract_propagation"),
    ("RND", "rename_plus_dependent_change"),
    ("MSI", "multi_site_state_invariant"),
    ("CCC", "caller_callee_coordination"),
    ("MIX", "mixed_coordination"),
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(relative: str, value: object) -> None:
    path = HERE / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def source(relative_to_study: str) -> dict[str, str]:
    path = STUDY / relative_to_study
    return {"path": relative_to_study, "raw_sha256": sha(path)}


def object_schema(version: str, role: str, required: list[str], properties: dict) -> dict:
    base = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "additionalProperties": False,
        "required": ["schema_version", "role", "anonymous_execution_id", "candidate_id", *required],
        "properties": {
            "schema_version": {"const": version},
            "role": {"const": role},
            "anonymous_execution_id": {"const": ROLES[role]},
            "candidate_id": {"type": "string", "pattern": "^SS2-(EFP|SIG|API|CON|RND|MSI|CCC|MIX)-(00[1-9]|01[0-8])$"},
        },
    }
    base["properties"].update(properties)
    return base


def main() -> None:
    write("schemas/HUMAN-EXECUTION-IDENTITY-BINDING.schema.json", {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object", "additionalProperties": False,
        "required": ["schema_version", "status", "roles", "private_human_bindings_confirmed", "claim_boundary"],
        "properties": {
            "schema_version": {"const": "ss2-g3-human-execution-identity-binding-v1"},
            "status": {"enum": ["PENDING_PRIVATE_LEDGER_CONFIRMATION", "SIGNED_FROZEN"]},
            "roles": {"type": "array", "minItems": 3, "maxItems": 3},
            "private_human_bindings_confirmed": {"type": "integer", "minimum": 0, "maximum": 3},
            "claim_boundary": {"type": "string", "minLength": 20},
        },
    })
    write("schemas/HUMAN-ROLE-ATTESTATION.schema.json", {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "additionalProperties": False,
        "required": ["schema_version", "status", "role", "anonymous_execution_id", "candidate_slot_universe", "allowed_input_manifest_sha256", "distinct_human_attestation", "forbidden_input_attestation", "no_candidate_content_before_signature", "signed_at_utc"],
        "properties": {
            "schema_version": {"const": "ss2-g3-human-role-attestation-v1"},
            "status": {"enum": ["UNSIGNED_TEMPLATE", "SIGNED_FROZEN"]},
            "role": {"enum": list(ROLES)}, "anonymous_execution_id": {"type": "string"},
            "candidate_slot_universe": {"const": "144 frozen empty SS2 slots"},
            "allowed_input_manifest_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "distinct_human_attestation": {"type": "boolean"},
            "forbidden_input_attestation": {"type": ["string", "null"]},
            "no_candidate_content_before_signature": {"const": True},
            "signed_at_utc": {"type": ["string", "null"]},
        },
    })
    write("schemas/HUMAN-AUTHOR-A-CANDIDATE.schema.json", object_schema(
        "ss2-g3-human-author-a-candidate-v1", "AUTHOR_A",
        ["slot_registry_sha256", "arm_neutral_task_statement", "authoritative_obligations", "freshness_attestation", "output_sha256"],
        {
            "slot_registry_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "arm_neutral_task_statement": {"type": "string", "minLength": 40},
            "authoritative_obligations": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 10}},
            "freshness_attestation": {"const": True}, "output_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        },
    ))
    write("schemas/TASK-CORRECTNESS-ORACLE.schema.json", {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "additionalProperties": False,
        "required": ["schema_version", "candidate_id", "author_a_raw_sha256", "obligations", "final_state_predicates", "hidden_from_generator_and_arms"],
        "properties": {
            "schema_version": {"const": "ss2-task-correctness-oracle-v1"}, "candidate_id": {"type": "string"},
            "author_a_raw_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "obligations": {"type": "array", "minItems": 1}, "final_state_predicates": {"type": "array", "minItems": 1},
            "hidden_from_generator_and_arms": {"const": True},
        },
    })
    write("schemas/HUMAN-AUTHOR-B-CANDIDATE.schema.json", object_schema(
        "ss2-g3-human-author-b-candidate-v1", "AUTHOR_B",
        ["author_a_raw_sha256", "fixture_tree_sha256", "reference_tree_sha256", "task_correctness_oracle_sha256", "verifier_tree_sha256", "wrong_variant_tree_sha256", "fixture_exercises_real_program_structure", "evaluated_model_assistance", "output_sha256"],
        {
            "author_a_raw_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "fixture_tree_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "reference_tree_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "task_correctness_oracle_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "verifier_tree_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "wrong_variant_tree_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "fixture_exercises_real_program_structure": {"const": True},
            "evaluated_model_assistance": {"const": False},
            "output_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        },
    ))
    write("schemas/MECHANICAL-IMPACT-ORACLE.schema.json", {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "additionalProperties": False,
        "required": ["schema_version", "candidate_id", "compiler_binding_sha256", "program_state_sha256", "sites", "access_log_sha256", "independent_of_correctness_artifacts"],
        "properties": {
            "schema_version": {"const": "ss2-mechanical-impact-oracle-v1"}, "candidate_id": {"type": "string"},
            "compiler_binding_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "program_state_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "sites": {"type": "array", "minItems": 1, "items": {"type": "object", "additionalProperties": False,
                "required": ["entity", "location", "graph_rule", "source_entity", "target_entity", "evidence_edge", "compiler_evidence_sha256"],
                "properties": {"entity": {"type": "string"}, "location": {"type": "string"}, "graph_rule": {"enum": ["caller", "signature_dependent", "effect_propagation", "contract_dependent", "dependent_module", "type_dependent", "dependency_edge"]}, "source_entity": {"type": "string"}, "target_entity": {"type": "string"}, "evidence_edge": {"type": "object"}, "compiler_evidence_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"}}}},
            "access_log_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "independent_of_correctness_artifacts": {"const": True},
        },
    })
    write("schemas/REPAIR-CLOSURE-FIDELITY-RECORD.schema.json", {
        "$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object", "additionalProperties": False,
        "required": ["schema_version", "candidate_id", "mechanical_impact_oracle_sha256", "repair_closure_sha256", "metrics", "checks", "disposition"],
        "properties": {
            "schema_version": {"const": "ss2-repair-closure-fidelity-record-v1"}, "candidate_id": {"type": "string"},
            "mechanical_impact_oracle_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "repair_closure_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "metrics": {"type": "object", "required": ["recall", "precision", "false_positive_count", "compiler_evidence_validity", "forbidden_access_count"]},
            "checks": {"type": "object"},
            "disposition": {"enum": ["PASS", "HOLD_SS2_REPAIR_CLOSURE_TREATMENT_FIDELITY"]},
        },
    })
    reviewer_checks = ["determinacy", "fixture_validity", "reference_validity", "verifier_validity", "task_correctness_oracle_validity", "mechanical_impact_oracle_validity", "repair_closure_fidelity", "plain_structured_serializer_equivalence", "substrate_equality", "coordination_task_eligibility", "floor_ceiling_risk", "freshness_historical_exclusion"]
    write("schemas/HUMAN-REVIEWER-C-CANDIDATE.schema.json", object_schema(
        "ss2-g3-human-reviewer-c-candidate-v1", "REVIEWER_C",
        ["author_a_raw_sha256", "author_b_raw_sha256", "mechanical_impact_oracle_sha256", "repair_closure_fidelity_record_sha256", "treatment_blind", "checks", "disposition", "output_sha256"],
        {
            "author_a_raw_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"}, "author_b_raw_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "mechanical_impact_oracle_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"}, "repair_closure_fidelity_record_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
            "treatment_blind": {"const": True},
            "checks": {"type": "object", "additionalProperties": False, "required": reviewer_checks, "properties": {name: {"enum": ["PASS", "FAIL"]} for name in reviewer_checks}},
            "disposition": {"enum": ["QUALIFIED_PENDING_MEMBERSHIP_FREEZE", "REJECTED_NO_REPAIR"]},
            "output_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        },
    ))

    candidates = []
    for code, stratum in STRATA:
        for order in range(1, 19):
            candidates.append({
                "candidate_id": f"SS2-{code}-{order:03d}", "stratum": stratum,
                "within_stratum_candidate_order": order, "content_state": "EMPTY",
                "membership": "UNASSIGNED_PREQUALIFICATION",
                "author_a": "BLOCKED_PENDING_HUMAN_BINDING_AND_ATTESTATION_FREEZE",
                "author_b": "BLOCKED_PENDING_SAME_CANDIDATE_AUTHOR_A_FREEZE",
                "mechanical_impact_oracle": "BLOCKED_PENDING_EXECUTABLE_PROGRAM_STATE",
                "reviewer_c": "BLOCKED_PENDING_ALL_PREDECESSOR_FREEZES",
            })
    write("CANDIDATE-SLOT-REGISTRY.json", {
        "schema_version": "ss2-g3-candidate-slot-registry-v1", "status": "FROZEN_EMPTY_SLOTS",
        "candidate_count": 144, "per_stratum": 18, "candidate_scientific_content": 0,
        "membership_assignment": "PROHIBITED_UNTIL_TREATMENT_BLIND_QUALIFICATION",
        "candidates": candidates,
    })
    write("HUMAN-EXECUTION-IDENTITY-BINDING.json", {
        "schema_version": "ss2-g3-human-execution-identity-binding-v1", "status": "PENDING_PRIVATE_LEDGER_CONFIRMATION",
        "roles": [{"role": role, "anonymous_execution_id": identity} for role, identity in ROLES.items()],
        "logical_ids_assigned": 3, "all_logical_ids_unique": True, "same_identity_multiple_roles": False,
        "private_human_bindings_confirmed": 0,
        "claim_boundary": "Anonymous protocol labels are frozen; distinct human identity and independence remain unverified until the private ledger and signed attestations freeze.",
    })
    write("ROLE-PROVISIONING.json", {
        "schema_version": "ss2-g3-role-provisioning-v1", "status": "FROZEN_MECHANICAL_ONLY",
        "roles": {
            "AUTHOR_A": {"identity": ROLES["AUTHOR_A"], "produces": ["arm-neutral task statement", "authoritative obligations"], "starts_after": "HUMAN_BINDING_AND_ATTESTATION_FREEZE_PASS"},
            "AUTHOR_B": {"identity": ROLES["AUTHOR_B"], "produces": ["real executable fixture", "canonical reference state", "Task Correctness Oracle", "functional verifier", "targeted wrong variants"], "starts_after": "SAME_CANDIDATE_AUTHOR_A_BYTES_FREEZE"},
            "REVIEWER_C": {"identity": ROLES["REVIEWER_C"], "produces": ["treatment-blind qualification decision"], "starts_after": "SAME_CANDIDATE_A_B_MIO_AND_FIDELITY_FREEZE"},
        },
        "reviewer_repair_forbidden": True, "evaluated_model_scientific_assistance_forbidden": True,
        "candidate_scientific_content": 0, "model_calls": 0,
    })
    write("MECHANICAL-IMPACT-ORACLE-ALLOWED-INPUT-MANIFEST.json", {
        "schema_version": "ss2-g3-mechanical-impact-oracle-allowed-input-v1", "status": "FROZEN_DENY_BY_DEFAULT", "default": "DENY",
        "allowed_inputs": ["candidate_program_state", "frozen_compiler", "AIR_program_graph", "dependency_graph", "type_graph", "effect_graph", "contract_graph"],
        "forbidden_inputs": ["reference_solution", "task_correctness_oracle", "verifier", "wrong_variants", "gold_completion_state", "task_hidden_structure", "model_outcomes", "arm_labels", "schedule_seed", "repair_closure_output"],
        "network": "DENY", "mutation": "DENY", "access_log_required": True, "candidate_scientific_content": 0, "model_calls": 0,
    })
    write("MECHANICAL-IMPACT-ORACLE-PIPELINE.json", {
        "schema_version": "ss2-g3-mechanical-impact-oracle-pipeline-v1", "status": "FROZEN_NOT_EXECUTED",
        "generator": source("execution-prep/g3/generate_mechanical_impact_oracle.py"),
        "compiler_binding": source("execution-prep/g1/SS2-COMPILER-RUNTIME-BINDING.json"),
        "oracle_schema": source("execution-prep/g3/schemas/MECHANICAL-IMPACT-ORACLE.schema.json"),
        "allowed_input_manifest": source("execution-prep/g3/MECHANICAL-IMPACT-ORACLE-ALLOWED-INPUT-MANIFEST.json"),
        "input_boundary": "scoped executable candidate program state only; not the Author-B package containing correctness artifacts",
        "derivation": "compiler/AIR graph reachability only", "output_visibility": "hidden from all study arms",
        "independent_from_repair_closure_generator": True, "candidate_executions": 0,
    })
    write("ROLE-ORDERING-FREEZE.json", {
        "schema_version": "ss2-g3-role-ordering-freeze-v1", "status": "FROZEN",
        "order": [
            "three distinct human bindings and signed attestations freeze before candidate content",
            "Author A produces and freezes same-candidate statement and obligations",
            "Author B receives only frozen same-candidate Author-A bytes and freezes executable scientific package",
            "Mechanical Impact Oracle pipeline receives only scoped frozen program state and compiler graphs and freezes independently",
            "repair-closure fidelity evaluator compares frozen M and generated C without correctness artifacts",
            "Reviewer C receives frozen predecessor artifacts and emits a treatment-blind decision without repair",
            "only after all treatment-blind qualification may membership and within-stratum selection order freeze",
        ],
        "predecessor_freeze_required": True, "reviewer_repair_forbidden": True,
        "membership_before_qualification_forbidden": True, "model_scientific_authorship_forbidden": True,
    })
    write("FRESHNESS-AND-HISTORICAL-EXCLUSION.json", {
        "schema_version": "ss2-g3-freshness-historical-exclusion-v1", "status": "FROZEN_RULE_PENDING_HUMAN_ATTESTATION",
        "candidate_universe": "144 fresh SS2 candidates", "excluded": ["all E4 task content and outcomes", "all E5 task content and outcomes", "all SS1 task content and outcomes", "all prior SS2 candidate scientific content"],
        "freshness_review_required_before_author_a_freeze": True, "human_freshness_attestation": "PENDING", "candidate_scientific_content": 0,
    })

    role_allowed = {
        "AUTHOR_A": {
            "allowed": [source("SS2-TASK-BANK-SPEC.md"), source("execution-prep/g3/CANDIDATE-SLOT-REGISTRY.json"), source("execution-prep/g3/schemas/HUMAN-AUTHOR-A-CANDIDATE.schema.json")],
            "forbidden": ["arm identity or schema", "repair-closure output", "Mechanical Impact Oracle", "Task Correctness Oracle", "reference", "verifier", "pilot/formal outcomes", "schedule seed"],
        },
        "AUTHOR_B": {
            "allowed": [source("SS2-TASK-BANK-SPEC.md"), source("execution-prep/g1/SS2-COMPILER-RUNTIME-BINDING.json"), source("execution-prep/g3/schemas/HUMAN-AUTHOR-B-CANDIDATE.schema.json"), source("execution-prep/g3/schemas/TASK-CORRECTNESS-ORACLE.schema.json")],
            "conditional_allowed": ["same-candidate frozen Author-A output only"], "evaluated_model_assistance": "DENY",
        },
        "REVIEWER_C": {
            "allowed": [source("SS2-TASK-BANK-SPEC.md"), source("SS2-ADMISSION-GATES.md"), source("SS2-TREATMENT-FIDELITY-ADMISSION.md"), source("execution-prep/g3/schemas/HUMAN-REVIEWER-C-CANDIDATE.schema.json")],
            "conditional_allowed": ["same-candidate frozen Author-A, Author-B, Mechanical-Impact-Oracle and repair-closure-fidelity artifacts only"],
            "repair_failed_candidates": "DENY",
        },
    }
    write("ALLOWED-INPUT-MANIFEST.json", {
        "schema_version": "ss2-g3-human-role-allowed-input-manifest-v1", "status": "FROZEN",
        "global_forbidden_inputs": ["model-authored official scientific content", "pilot/formal outcomes", "schedule seed", "premature membership labels", "another role draft before predecessor freeze", "historical E4/E5/SS1 scientific task content"],
        "roles": role_allowed, "candidate_scientific_content": 0, "model_calls": 0,
    })
    manifest_sha = sha(HERE / "ALLOWED-INPUT-MANIFEST.json")
    for role, identity in ROLES.items():
        write(f"attestations/PRE-AUTHORING-{role}.json", {
            "schema_version": "ss2-g3-human-role-attestation-v1", "status": "UNSIGNED_TEMPLATE",
            "role": role, "anonymous_execution_id": identity, "candidate_slot_universe": "144 frozen empty SS2 slots",
            "allowed_input_manifest_sha256": manifest_sha, "distinct_human_attestation": False,
            "forbidden_input_attestation": None, "no_candidate_content_before_signature": True, "signed_at_utc": None,
        })
    write("G3-PROVISIONING-STATUS.json", {
        "schema_version": "ss2-g3-provisioning-status-v1", "SS2_G3_MECHANICAL_PROVISIONING": "READY_FOR_FREEZE",
        "candidate_slots": 144, "candidate_scientific_content": 0, "human_scientific_role_execution": "NOT_STARTED",
        "identity_status": "3_ANONYMOUS_LABELS_FROZEN_HUMAN_BINDINGS_PENDING", "signed_attestations": "0_OF_3",
        "SS2_G2_COMMON_PATH": "FROZEN_PASS", "SS2_G2_PER_CANDIDATE_FIDELITY": "PENDING_G3_CONTENT", "SS2_G2_OVERALL": "OPEN",
        "membership": "UNASSIGNED_PREQUALIFICATION", "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED", "model_calls": 0,
    })
    print(json.dumps({"candidate_slots": len(candidates), "per_stratum": 18, "candidate_scientific_content": 0, "model_calls": 0}, indent=2))


if __name__ == "__main__":
    main()
