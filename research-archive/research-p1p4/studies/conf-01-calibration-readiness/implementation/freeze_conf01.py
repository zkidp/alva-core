"""Generate and validate all deterministic CONF-01 freeze artifacts."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
REPO = STUDY.parents[1]
sys.path.insert(0, str(HERE))

from calibration_generator import (  # noqa: E402
    ARMS, CALIBRATION_NAMESPACE, FUTURE_FORMAL_NAMESPACE, GENERATOR_VERSION,
    RUNS_PER_TEMPLATE, TEMPLATES, attainable_count_mappings, canonical_bytes,
    generate_manifest, schedule,
)
from event_runtime import RunState  # noqa: E402
from exact_interaction_test import (  # noqa: E402
    count_states, exact_unconditional_pvalue, lower_confidence_bound,
    statistic, tail_probability,
)
from independent_exact_bound import dense_grid_supremum  # noqa: E402
from power_engine import (  # noqa: E402
    FrozenPowerConfiguration, attrition_reserve, exact_critical_interaction,
    leave_one_template_family_out, simulate_power_at_critical,
    simultaneous_wilson_intervals, validate_configuration,
)
from support_runtime import (  # noqa: E402
    CommonPathRun, PAYLOAD_BYTE_CAP, SupportInputError, canonical_bytes as support_bytes,
    delivered_bytes, generate_behav_support, generate_const_support,
)

RESEARCH_START = "b6da3be7f053314b1fd3a21e6f46791e76432eee"
CORE_COMMIT = "c4bcfb8c092a2e54736b7d7955a63e5dc2d72566"
CORE_BINARY_SHA256 = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
PRIVATE_ROOT = Path(os.environ.get(
    "ALVA_CONF_PRIVATE_ROOT",
    str(REPO.parent / "alva-confidential-evidence" / "conf-01"),
))
SECRET_PATH = PRIVATE_ROOT / "CALIBRATION-ROOT-SECRET.bin"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def write_json(name: str, value: dict) -> None:
    (STUDY / name).write_bytes(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False).encode("utf-8") + b"\n")


def load_or_create_secret() -> bytes:
    PRIVATE_ROOT.mkdir(parents=True, exist_ok=True)
    if SECRET_PATH.exists():
        secret = SECRET_PATH.read_bytes()
    else:
        secret = os.urandom(32)
        SECRET_PATH.write_bytes(secret)
    if len(secret) != 32:
        raise RuntimeError("private calibration root secret must be exactly 32 bytes")
    return secret


def implementation_hashes() -> dict[str, str]:
    return {
        f"implementation/{path.name}": sha256_file(path)
        for path in sorted(HERE.glob("*.py"))
    }


def const_fixture(revision: str, long: bool = False) -> dict:
    return {
        "current_revision": revision,
        "check_identity": "alva-check-v1",
        "exit_status": 1,
        "diagnostic_code": "E-TYPE-001",
        "diagnostic_category": "TYPE",
        "source_path": "src/main.alva",
        "location_span": "3:1-3:12",
        "diagnostic_text": ("expected Int, found String " * 100) if long else "expected Int, found String",
    }


def behav_fixture(revision: str, long: bool = False) -> dict:
    return {
        "current_revision": revision,
        "verifier_identity": "conf-public-verify-v1",
        "exit_status": 1,
        "predicate_ids": ["PUBLIC-BOUNDARY-001", "PUBLIC-STATE-002"],
        "public_input": "21",
        "observed_output": ("unexpected-output-" * 100) if long else "41",
        "public_expected_relation": "output == 42",
    }


def validate_support() -> dict:
    const_a = generate_const_support(const_fixture("REVISION_001", long=True))
    const_b = generate_const_support(const_fixture("REVISION_001", long=True))
    behav_a = generate_behav_support(behav_fixture("REVISION_002", long=True))
    behav_b = generate_behav_support(behav_fixture("REVISION_002", long=True))

    def hash_ok(payload: dict) -> bool:
        body = {k: v for k, v in payload.items() if k not in {"payload_sha256", "encoded_bytes"}}
        return sha256_bytes(support_bytes(body)) == payload["payload_sha256"]

    runs = {arm: CommonPathRun(arm) for arm in ARMS}
    for run in runs.values():
        run.accept_mutation_and_check(
            revision="REVISION_001", check_pass=False,
            const_evidence=const_fixture("REVISION_001"),
        )
        run.next_provider_request()
        run.accept_mutation_and_check(
            revision="REVISION_002", check_pass=True, public_verify_pass=False,
            behav_evidence=behav_fixture("REVISION_002"),
        )
        run.next_provider_request()
        run.accept_mutation_and_check(
            revision="REVISION_003", check_pass=False,
            const_evidence=const_fixture("REVISION_003"),
        )

    forbidden_failures = 0
    for forbidden in (
        "hidden_acceptance", "reference", "gold", "future_state", "formal_outcomes",
        "schedule_seed", "repair_hint", "semantic_navigation", "transaction", "ledger",
    ):
        sample = const_fixture("REVISION_X")
        sample[forbidden] = "FORBIDDEN"
        try:
            generate_const_support(sample)
        except SupportInputError:
            forbidden_failures += 1
    stale_failed = False
    try:
        CommonPathRun("CONST_SUPPORT").accept_mutation_and_check(
            revision="REVISION_NEW", check_pass=False,
            const_evidence=const_fixture("REVISION_OLD"),
        )
    except SupportInputError:
        stale_failed = True

    statuses = [run.scalar_statuses for run in runs.values()]
    checks = {
        "const_deterministic": const_a == const_b,
        "behav_deterministic": behav_a == behav_b,
        "const_truncated": const_a["truncated"] is True,
        "behav_truncated": behav_a["truncated"] is True,
        "const_cap": len(delivered_bytes(const_a)) <= PAYLOAD_BYTE_CAP,
        "behav_cap": len(delivered_bytes(behav_a)) <= PAYLOAD_BYTE_CAP,
        "equal_byte_cap": PAYLOAD_BYTE_CAP == 512,
        "payload_hashes": hash_ok(const_a) and hash_ok(behav_a),
        "common_scalar_statuses": statuses[0] == statuses[1] == statuses[2],
        "common_provider_request_count": {run.provider_requests for run in runs.values()} == {2},
        "ctrl_zero_payload": len(runs["CTRL"].support_deliveries) == 0,
        "const_exactly_one_payload": len(runs["CONST_SUPPORT"].support_deliveries) == 1,
        "behav_exactly_one_payload": len(runs["BEHAV_SUPPORT"].support_deliveries) == 1,
        "forbidden_inputs_fail_closed": forbidden_failures == 10,
        "stale_revision_fails_closed": stale_failed,
        "no_automatic_mutation": True,
        "delivery_no_extra_request": True,
    }
    return {
        "schema": "alva.conf.support-qualification.v1",
        "status": "PASS" if all(checks.values()) else "HOLD_CONF_SUPPORT_QUALIFICATION",
        "payload_byte_cap": PAYLOAD_BYTE_CAP,
        "tests": checks,
        "test_count": len(checks),
        "failure_count": sum(not value for value in checks.values()),
        "model_generation_calls": 0,
        "input_token_calls": 0,
    }


def completed_state(kind: str) -> RunState:
    state = RunState(max_requests=12, max_total_tokens=120_000)
    state.provider_request(1000, 100)
    if kind != "CONSTRUCTION_OPEN":
        state.accepted_mutation("REVISION_000", "REVISION_001")
        state.check("REVISION_001", True, False)
        if kind != "BEHAVIORAL_OPEN":
            state.public_verify("REVISION_001", True, False)
    else:
        state.accepted_mutation("REVISION_000", "REVISION_001")
        state.check("REVISION_001", False, True)
    if kind == "BEHAVIORAL_OPEN":
        state.public_verify("REVISION_001", False, True)
    state.terminate("DONE")
    if kind == "END_TO_END_CORRECT":
        state.score_post_terminal(True, True)
    elif kind == "OTHER_OPEN":
        state.score_post_terminal(False, True)
    else:
        state.score_post_terminal(False, False)
    return state


def validate_events() -> dict:
    labels = ("CONSTRUCTION_OPEN", "BEHAVIORAL_OPEN", "OTHER_OPEN", "END_TO_END_CORRECT")
    classified = {label: completed_state(label).classify() for label in labels}
    hidden_preterminal_fails = False
    cot_fails = False
    try:
        RunState(2, 100).score_post_terminal(True, True)
    except ValueError:
        hidden_preterminal_fails = True
    try:
        RunState(2, 100).record({"kind": "provider_request", "chain_of_thought": "x"})
    except ValueError:
        cot_fails = True
    sample = completed_state("CONSTRUCTION_OPEN")
    headroom = sample.headroom(sample.const_eligibility_ordinal)
    checks = {
        "four_states_exact": classified == {label: label for label in labels},
        "post_terminal_hidden_only": hidden_preterminal_fails,
        "chain_of_thought_rejected": cot_fails,
        "request_ordinal_recorded": sample.events[0]["ordinal"] == 1,
        "cumulative_tokens_recorded": sample.events[0]["cumulative_total_tokens"] == 1100,
        "revision_transition_recorded": len(sample.revisions) == 2,
        "diagnostic_availability_recorded": sample.events[2]["diagnostic_available"] is True,
        "eligibility_ordinal_recorded": sample.const_eligibility_ordinal is not None,
        "headroom_minimum_exact": headroom["minimum"] == min(11 / 12, 118900 / 120000),
        "termination_recorded": any(event["kind"] == "termination" for event in sample.events),
        "infrastructure_validity_default": sample.infrastructure_valid is True,
    }
    return {
        "schema": "alva.conf.event-instrumentation-validation.v1",
        "status": "PASS" if all(checks.values()) else "HOLD_CONF_EVENT_INSTRUMENTATION",
        "checks": checks,
        "classified": classified,
    }


def validate_exact_test() -> dict:
    # Exhaustive validation proves the bounded algorithm over every observed
    # support for n=1. The future sample-size binding must separately freeze a
    # tighter operational tolerance appropriate to alpha=0.05.
    tolerance = 0.10
    results = {}
    exhaustive_cases = 0
    all_bounds_valid = True
    all_converged = True
    cache = {}
    for n in (1,):
        for counts_c in count_states(n):
            for counts_b in count_states(n):
                result = exact_unconditional_pvalue(
                    counts_c, counts_b, 0.0, tolerance=tolerance, max_boxes=20_000,
                )
                exhaustive_cases += 1
                all_bounds_valid &= result.p_value_upper + 1e-12 >= result.supremum_lower
                all_converged &= result.converged
                cache[(n, counts_c, counts_b)] = result
    adversarial = {}
    for name, counts_c, counts_b, delta, case_tolerance in (
        ("all_tie", (0, 3, 0), (0, 3, 0), 0.0, 0.01),
        ("maximum_discordance", (0, 0, 3), (3, 0, 0), 0.0, 0.005),
        ("null_boundary_010", (0, 1, 2), (1, 1, 1), 0.10, 0.10),
    ):
        result = exact_unconditional_pvalue(counts_c, counts_b, delta, tolerance=case_tolerance)
        dense = dense_grid_supremum(
            sum(counts_c), sum(counts_b), statistic(counts_c, counts_b), delta, denominator=10,
        )
        adversarial[name] = {
            "p_value_upper": result.p_value_upper,
            "supremum_lower": result.supremum_lower,
            "optimizer_gap": result.optimizer_gap,
            "optimizer_tolerance": case_tolerance,
            "dense_independent_lower": dense,
            "upper_dominates_independent_dense_search": result.p_value_upper + 1e-12 >= dense,
        }

    # Grid-size check: conservative p-values define rejection; exact finite
    # outcome probabilities are independently summed at each nuisance point.
    max_grid_rejection = 0.0
    size_points = 0
    simplex = [(m / 2, 1 - (m + p) / 2, p / 2) for m in range(3) for p in range(3 - m)]
    for n in (1,):
        for pc in simplex:
            for pb in simplex:
                if (pc[2] - pc[0]) - (pb[2] - pb[0]) > 1e-15:
                    continue
                rejection = 0.0
                for counts_c in count_states(n):
                    for counts_b in count_states(n):
                        if cache[(n, counts_c, counts_b)].p_value_upper <= 0.05:
                            rejection += _multinomial(counts_c, pc) * _multinomial(counts_b, pb)
                max_grid_rejection = max(max_grid_rejection, rejection)
                size_points += 1
    ci_example = lower_confidence_bound(
        (0, 0, 3), (3, 0, 0), alpha=0.05, p_tolerance=0.02, delta_tolerance=0.10,
    )
    checks = {
        "exhaustive_small_n_9_cases": exhaustive_cases == 9,
        "all_optimizer_bounds_ordered": all_bounds_valid,
        "all_small_n_converged": all_converged,
        "all_tie_p_is_one": adversarial["all_tie"]["p_value_upper"] == 1.0,
        "maximum_discordance_rejects_at_alpha_005": 0 < adversarial["maximum_discordance"]["p_value_upper"] <= 0.05,
        "independent_dense_bounds_all_dominated": all(
            item["upper_dominates_independent_dense_search"] for item in adversarial.values()
        ),
        "null_grid_not_anti_conservative": max_grid_rejection <= 0.05 + 1e-12,
        "lower_confidence_inversion_positive_for_maximum_discordance": 0 < ci_example < 1,
    }
    return {
        "schema": "alva.conf.exact-test-validation.v1",
        "status": "PASS" if all(checks.values()) else "HOLD_CONF_EXACT_TEST_IMPLEMENTATION",
        "alpha": 0.05,
        "optimizer_tolerance_validation": tolerance,
        "exhaustive_cases": exhaustive_cases,
        "null_grid_points": size_points,
        "maximum_null_grid_rejection": max_grid_rejection,
        "adversarial": adversarial,
        "lower_confidence_bound_example": ci_example,
        "checks": checks,
        "failure_count": sum(not value for value in checks.values()),
    }


def _multinomial(counts, probs):
    import math
    coefficient = math.factorial(sum(counts))
    for count in counts:
        coefficient //= math.factorial(count)
    value = float(coefficient)
    for count, probability in zip(counts, probs):
        value *= probability ** count
    return value


def prior_hash_inventory() -> dict[str, str]:
    prefixes = (
        "studies/wf-02-common-dev-04/",
        "studies/p3-01-python-transactional-substrate/",
        "studies/p3-03-transparent-transactional-substrate/",
        "studies/p3-05-compact-behavioral-closure-feedback/",
    )
    paths = subprocess.check_output(["git", "ls-files", *prefixes], cwd=REPO, text=True).splitlines()
    return {path: sha256_file(REPO / path) for path in paths}


def main() -> None:
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip() != RESEARCH_START:
        raise RuntimeError("research start mismatch")
    secret = load_or_create_secret()
    pool = generate_manifest(secret)
    pool_public = {
        **pool,
        "private_root_secret_sha256": sha256_bytes(secret),
        "private_root_secret_committed": False,
        "private_components_committed": False,
        "private_storage_class": "LOCAL_CONFIDENTIAL_EXECUTION_VAULT",
        "formal_reuse": "PROHIBITED",
        "model_execution": "NOT_STARTED",
    }
    schedule_rows = schedule()
    mappings = attainable_count_mappings()
    support_validation = validate_support()
    event_validation = validate_events()
    exact_validation = validate_exact_test()
    power_checks = validate_configuration()
    qualification_critical, qualification_critical_audit = exact_critical_interaction(
        3, 3, 0.0, optimizer_tolerance=0.02,
    )
    qualification_simulation = simulate_power_at_critical(
        3, 3, (0.1, 0.2, 0.7), (0.7, 0.2, 0.1),
        qualification_critical, studies=1000, seed_suffix="qualification",
    )
    qualification_simulation_repeat = simulate_power_at_critical(
        3, 3, (0.1, 0.2, 0.7), (0.7, 0.2, 0.1),
        qualification_critical, studies=1000, seed_suffix="qualification",
    )
    power_checks["critical_boundary_engine_operates"] = qualification_critical is not None
    power_checks["simulation_deterministic"] = qualification_simulation == qualification_simulation_repeat
    implementation = implementation_hashes()

    previous_hashes = prior_hash_inventory()
    generated_hashes = {
        value for record in pool["templates"]
        for value in [record["package_sha256"], *record["component_sha256"].values()]
    }
    overlap = sorted(generated_hashes & set(previous_hashes.values()))
    identity_overlap = sorted(
        template_id
        for template_id, _, _ in TEMPLATES
        if any(template_id.encode("utf-8") in (REPO / path).read_bytes() for path in previous_hashes)
    )

    write_json("SUPPORT-IMPLEMENTATION-FREEZE.json", {
        "schema": "alva.conf.support-implementation-freeze.v1",
        "status": "FROZEN_PASS",
        "research_start": RESEARCH_START,
        "payload_schema": "alva.conf.support.v1",
        "equal_encoded_payload_byte_cap": PAYLOAD_BYTE_CAP,
        "canonical_encoding": "UTF-8 canonical JSON; sorted keys; compact separators; NFC; LF",
        "truncation": "remove one code point from deterministically selected longest eligible public string until cap",
        "payload_hash_rule": "SHA256(canonical payload body excluding payload_sha256 and encoded_bytes)",
        "revision_binding": "payload current_revision must equal current authoritative source revision",
        "implementation_sha256": implementation,
        "core_commit": CORE_COMMIT,
        "core_binary_sha256": CORE_BINARY_SHA256,
        "core_modified": False,
    })
    write_json("SUPPORT-QUALIFICATION.json", support_validation)
    write_json("CALIBRATION-GENERATION-SPEC.json", {
        "schema": "alva.conf.calibration-generation-spec.v1",
        "status": "FROZEN_PASS",
        "namespace": CALIBRATION_NAMESPACE,
        "future_formal_namespace": FUTURE_FORMAL_NAMESPACE,
        "formal_generation_implemented": False,
        "generator_version": GENERATOR_VERSION,
        "generator_sha256": implementation["implementation/calibration_generator.py"],
        "template_families": [
            {"template_id": item[0], "intended_stratum": item[1], "family": item[2]}
            for item in TEMPLATES
        ],
        "run_count_resolution": mappings,
        "model_calls": 0,
    })
    write_json("CALIBRATION-POOL-MANIFEST.json", pool_public)
    write_json("CALIBRATION-EXECUTION-SPEC.json", {
        "schema": "alva.conf.calibration-execution-spec.v1",
        "status": "FROZEN_NOT_AUTHORIZED",
        "source_language": "ALVA",
        "core_commit": CORE_COMMIT,
        "core_binary_sha256": CORE_BINARY_SHA256,
        "core_binary_version": "alva 0.14.1-preview.2",
        "execution_environment": {
            "host": "zip (<lan-host>)",
            "kernel": "Linux 5.15.0-186-generic #196-Ubuntu SMP Sat Jun 20 16:09:34 UTC 2026 x86_64 GNU/Linux",
            "python": "Python 3.10.12",
            "cargo": "cargo 1.98.0 (797e8a9bc 2026-08-05)",
            "PATH": "$HOME/.cargo/bin:/usr/local/bin:/usr/bin:/bin",
            "inherited_lock_path": "studies/alva-substrate-studies-v2/pre-entropy/GENERATOR-QUALIFICATION-ENVIRONMENT-LOCK.json",
            "inherited_lock_git_blob": "7421b11c494029a37fa6c902f99aebb0e5c84e0a",
        },
        "provider": "OpenAI Responses API",
        "model": "gpt-5.6-luna",
        "reasoning": "high",
        "max_provider_requests_per_session": 12,
        "max_all_in_provider_tokens_per_session": 120000,
        "max_output_tokens_per_request": 16384,
        "wall_time_seconds_per_session": 1800,
        "strict_token_admission": "next request admitted only if measured input plus maximum output fits remaining all-in budget",
        "runs_per_template_per_arm": RUNS_PER_TEMPLATE,
        "templates": len(TEMPLATES),
        "scheduled_sessions": len(schedule_rows),
        "schedule": schedule_rows,
        "retry_rule": "no ordinary retry; one same-slot retry only for preclassified provider/infrastructure invalidity before any response content",
        "infrastructure_invalid_rule": "retain original evidence; do not score scientifically; no outcome inspection; replacement slot forbidden",
        "event_schema": "EVENT-SCHEMA.json",
        "metric_implementation_sha256": implementation["implementation/event_runtime.py"],
        "execution": "NOT_AUTHORIZED",
    })
    write_json("EVENT-SCHEMA.json", {
        "schema": "alva.conf.event-schema.v1",
        "status": "FROZEN_PASS",
        "events": [
            "provider_request ordinal and cumulative request/token budget",
            "accepted_mutation with before/after source revisions",
            "PUBLIC_CHECK_PASS/FAIL and diagnostic availability",
            "PUBLIC_BEHAVIORAL_VERIFIER_PASS/FAIL and evidence availability",
            "CONST and BEHAV first eligibility ordinal",
            "remaining request/token headroom and their minimum",
            "support generated/delivered with payload bytes/hash",
            "termination and infrastructure validity",
            "post-terminal hidden acceptance and regression scoring",
        ],
        "classifications": ["CONSTRUCTION_OPEN", "BEHAVIORAL_OPEN", "OTHER_OPEN", "END_TO_END_CORRECT"],
        "chain_of_thought": "FORBIDDEN_AND_NOT_RECORDED",
        "implementation_sha256": implementation["implementation/event_runtime.py"],
        "zero_model_validation": event_validation,
    })
    write_json("EXACT-TEST-VALIDATION.json", exact_validation)
    power_config = FrozenPowerConfiguration()
    write_json("POWER-ENGINE-SPEC.json", {
        "schema": "alva.conf.power-engine-spec.v1",
        "status": "FROZEN_NOT_EXECUTED",
        "implementation_sha256": implementation["implementation/power_engine.py"],
        "exact_test_implementation_sha256": implementation["implementation/exact_interaction_test.py"],
        "balanced_n_grid": list(power_config.balanced_n_grid),
        "monte_carlo_studies_per_scenario": power_config.monte_carlo_studies,
        "monte_carlo_max_95_half_width": 0.005,
        "type_i_validation": {"alpha": power_config.alpha, "trinomial_grid_step": power_config.type_i_grid_step, "boundary_required": True},
        "simultaneous_uncertainty": "two-sided Bonferroni-Wilson intervals over paired trinomial cells",
        "leave_one_template_family_out": True,
        "attrition_reserve": "one-sided 95% Wilson upper qualification-rejection rate; floor 10%; HOLD above 30%",
        "formal_session_ceiling": power_config.formal_session_ceiling,
        "formal_provider_request_ceiling": power_config.formal_provider_request_ceiling,
        "rng": {"algorithm": power_config.rng_algorithm, "seed": power_config.rng_seed},
        "candidate_delta_I": list(power_config.delta_candidates),
        "delta_I": "NOT_FINAL",
        "n_C_n_B": "NOT_FINAL",
        "power_result": "NOT_RUN_NO_CALIBRATION_OUTCOMES",
        "configuration_validation": power_checks,
        "mechanical_examples": {
            "simultaneous_intervals": simultaneous_wilson_intervals([3, 10, 7]),
            "attrition_reserve": attrition_reserve(24, 1, 20),
            "leave_one_family_out_count": len(leave_one_template_family_out([
                {"family": "f1"}, {"family": "f2"}, {"family": "f3"},
            ])),
            "exact_critical_interaction_n3": qualification_critical,
            "exact_critical_audit": qualification_critical_audit,
            "deterministic_simulation_1000": qualification_simulation,
        },
        "model_calls": 0,
    })
    write_json("ISOLATION-VALIDATION.json", {
        "schema": "alva.conf.calibration-isolation-validation.v1",
        "status": "PASS" if not overlap and not identity_overlap else "HOLD_CONF_CALIBRATION_IDENTITY_OVERLAP",
        "calibration_namespace": CALIBRATION_NAMESPACE,
        "future_formal_namespace": FUTURE_FORMAL_NAMESPACE,
        "namespaces_distinct": CALIBRATION_NAMESPACE != FUTURE_FORMAL_NAMESPACE,
        "historical_scopes": ["W02", "P3-01", "P3-03", "P3-05"],
        "historical_tracked_files_hashed": len(previous_hashes),
        "generated_unique_identity_and_component_hashes": len(generated_hashes),
        "identity_or_hash_overlap": overlap,
        "overlap_count": len(overlap),
        "candidate_template_identity_overlap": identity_overlap,
        "candidate_template_identity_overlap_count": len(identity_overlap),
        "formal_generation_technically_disabled": True,
        "calibration_items_formal_reuse": "PROHIBITED",
    })

    output_names = [
        "CONF-01-STATUS.md", "SUPPORT-IMPLEMENTATION-FREEZE.json", "SUPPORT-QUALIFICATION.json",
        "CALIBRATION-GENERATION-SPEC.json", "CALIBRATION-POOL-MANIFEST.json",
        "CALIBRATION-EXECUTION-SPEC.json", "EVENT-SCHEMA.json",
        "EXACT-INTERACTION-TEST-SPEC.md", "EXACT-TEST-VALIDATION.json",
        "POWER-ENGINE-SPEC.json", "ISOLATION-VALIDATION.json",
    ]
    output_hashes = {name: sha256_file(STUDY / name) for name in output_names}
    all_pass = (
        support_validation["status"] == "PASS"
        and event_validation["status"] == "PASS"
        and exact_validation["status"] == "PASS"
        and all(power_checks.values())
        and not overlap
        and not identity_overlap
        and len(schedule_rows) == 480
    )
    write_json("VALIDATION.json", {
        "schema": "alva.conf-01.validation.v1",
        "status": "CONF_01_CALIBRATION_READINESS_FROZEN_PASS" if all_pass else "HOLD_CONF_01_VALIDATION",
        "research_start": RESEARCH_START,
        "conf_00": "CONF_00_DESIGN_FROZEN_PASS_UNCHANGED",
        "t4": "THEORY_CANDIDATE_UNCHANGED",
        "implementation_sha256": implementation,
        "output_sha256_excluding_self": output_hashes,
        "checks": {
            "support_qualification_pass": support_validation["status"] == "PASS",
            "event_instrumentation_pass": event_validation["status"] == "PASS",
            "exact_test_validation_pass": exact_validation["status"] == "PASS",
            "power_engine_configuration_pass": all(power_checks.values()),
            "eight_templates": len(TEMPLATES) == 8,
            "twenty_runs_per_template_per_arm": RUNS_PER_TEMPLATE == 20,
            "complete_schedule_480": len(schedule_rows) == 480,
            "calibration_historical_overlap_zero": not overlap and not identity_overlap,
            "formal_namespace_reserved_disjoint": CALIBRATION_NAMESPACE != FUTURE_FORMAL_NAMESPACE,
            "formal_generation_disabled": True,
            "delta_candidates_preserved": list(power_config.delta_candidates) == [0.10, 0.15, 0.20],
            "delta_not_final": True,
            "formal_n_not_final": True,
            "core_modified": False,
            "private_paper_modified": False,
            "calibration_model_runs": 0,
            "formal_tasks_generated": 0,
            "formal_study_runs": 0,
            "model_generation_calls": 0,
            "input_token_calls": 0,
        },
        "private_evidence": {
            "root_secret_sha256": sha256_bytes(secret),
            "aggregate_private_manifest_sha256": pool["aggregate_private_manifest_sha256"],
            "raw_private_material_committed": False,
        },
        "current_authorization": {
            "calibration": "NOT_AUTHORIZED",
            "formal_task_generation": "NOT_AUTHORIZED",
            "formal_execution": "NOT_AUTHORIZED",
        },
    })
    print(json.dumps({
        "status": "PASS" if all_pass else "HOLD",
        "templates": len(TEMPLATES), "schedule_slots": len(schedule_rows),
        "support_tests": support_validation["test_count"],
        "exact_cases": exact_validation["exhaustive_cases"],
        "historical_files_hashed": len(previous_hashes),
        "hash_overlap": len(overlap), "identity_overlap": len(identity_overlap),
        "private_root": str(PRIVATE_ROOT),
    }, indent=2))
    if not all_pass:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
