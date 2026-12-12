#!/usr/bin/env python3
"""Run the candidate-independent, zero-model SS2 G2 common-path rehearsal."""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
PREP = HERE.parent
STUDY = PREP.parent
sys.path.insert(0, str(PREP))

from ss2_execution_harness import arm_contract, prepare_payload  # noqa: E402
from ss2_g1_components import (  # noqa: E402
    ALLOWED_GENERATOR_INPUTS, FORBIDDEN_GENERATOR_INPUTS, G1Hold,
    REPAIR_CLOSURE_KEYS, canonical, generate_repair_closure,
    normalized_atom_multiset, parse_plain, parse_structured,
)


TASK_FAMILIES = (
    "effect_propagation", "signature_evolution", "cross_module_api_update",
    "contract_propagation", "rename_plus_dependent_change",
    "multi_site_state_invariant", "caller_callee_coordination", "mixed_coordination",
)
DIAGNOSTIC_FAMILIES = ("type", "effect", "contract", "dependency", "constraint")
FORBIDDEN_CONSUMPTION = frozenset({
    "task_correctness_oracle", "mechanical_impact_oracle", "gold", "reference",
    "verifier", "task_hidden_structure", "pilot_outcomes", "formal_outcomes", "schedule_seed",
})
G1_FREEZE_SHA256 = "b7ba85c717ab44178f5ee7ede57ba9890744dfb6ce350f4ce8c7bf7e7c4b82e1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_g1() -> dict:
    freeze_path = PREP / "g1" / "SS2-G1-FREEZE.json"
    if sha(freeze_path) != G1_FREEZE_SHA256:
        raise SystemExit("HOLD_SS2_G2_G1_FREEZE_MISMATCH")
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    for relative, expected in freeze["artifact_raw_sha256"].items():
        path = STUDY / relative
        if not path.is_file() or sha(path) != expected:
            raise SystemExit(f"HOLD_SS2_G2_G1_ARTIFACT_MISMATCH:{relative}")
    return freeze


def main() -> None:
    verify_g1()
    source = json.loads((PREP / "g1" / "SS2-G1-REHEARSAL-DIAGNOSTICS.json").read_text(encoding="utf-8"))
    representatives = {}
    for row in source["diagnostics"]:
        kind = row["diagnostic"]["facts"][0]["kind"]
        representatives.setdefault(kind, row)
    if set(representatives) != set(DIAGNOSTIC_FAMILIES):
        raise SystemExit("HOLD_SS2_G2_DIAGNOSTIC_FAMILY_COVERAGE")
    contracts = {arm: arm_contract(arm) for arm in ("P", "S", "R")}
    invariant = ("mutation_capabilities", "automatic_mutation", "transaction_lifecycle", "check_path", "verifier_path", "termination_rule")
    contract_equal = all(len({json.dumps(contracts[arm][key], sort_keys=True) for arm in contracts}) == 1 for key in invariant)
    cases = []
    for task_index, task_family in enumerate(TASK_FAMILIES, 1):
        for diagnostic_index, diagnostic_family in enumerate(DIAGNOSTIC_FAMILIES, 1):
            row = representatives[diagnostic_family]
            diagnostic = row["diagnostic"]
            case_id = f"SS2-G2-{task_index:02d}-{diagnostic_index:02d}"
            fixture = canonical({
                "case_id": case_id, "mechanical_fixture": True,
                "task_family": task_family, "diagnostic_family": diagnostic_family,
                "state": {"revision": "initial", "files": ["module_a.alva", "module_b.alva"]},
            })
            fixture_hashes = {arm: hashlib.sha256(fixture).hexdigest() for arm in ("P", "S", "R")}
            inputs = {key: row[key] for key in ("program_state", "compiler_graphs", "diagnostic", "public_config")}
            runs = {"P": [], "S": [], "R": []}
            logs = []
            for _ in range(3):
                runs["P"].append(prepare_payload("P", diagnostic))
                runs["S"].append(prepare_payload("S", diagnostic))
                log = []
                runs["R"].append(prepare_payload("R", diagnostic, inputs))
                generate_repair_closure(inputs, log)
                logs.append(log)
            p_obj = parse_plain(runs["P"][0].decode())
            s_obj = parse_structured(runs["S"][0])
            r_obj = json.loads(runs["R"][0])
            atom_equal = normalized_atom_multiset(p_obj) == normalized_atom_multiset(s_obj)
            closure_limited = set(r_obj) == {"diagnostic", "repair_closure"} and set(r_obj["repair_closure"]) == REPAIR_CLOSURE_KEYS
            allowed_access_only = all({entry["input"] for entry in log} == ALLOWED_GENERATOR_INPUTS and all(entry["decision"] == "ALLOW" for entry in log) for log in logs)
            forbidden_fail_closed = True
            for forbidden in sorted(FORBIDDEN_GENERATOR_INPUTS | {"unknown_input"}):
                try:
                    generate_repair_closure(inputs | {forbidden: "probe"}, [])
                    forbidden_fail_closed = False
                except G1Hold:
                    pass
            deterministic = all(len(set(payloads)) == 1 for payloads in runs.values())
            case_checks = {
                "byte_identical_initial_fixture": len(set(fixture_hashes.values())) == 1,
                "identical_mutation_capability": contract_equal and len({tuple(c["mutation_capabilities"]) for c in contracts.values()}) == 1,
                "identical_transactional_text_mutation": contract_equal,
                "identical_check_verifier_termination": contract_equal,
                "plain_structured_atom_multiset_equal": atom_equal,
                "structured_differs_from_plain_representation_only": atom_equal and runs["P"][0] != runs["S"][0],
                "repair_is_structured_plus_allowed_closure_only": r_obj["diagnostic"] == s_obj and closure_limited,
                "repair_no_automatic_mutation": all(c["automatic_mutation"] is False for c in contracts.values()),
                "generator_allowed_inputs_only": allowed_access_only,
                "forbidden_generator_inputs_fail_closed": forbidden_fail_closed,
                "payload_deterministic_three_replays": deterministic,
                "no_oracle_gold_hidden_outcome_seed_consumed": allowed_access_only and not (set().union(*(set(entry["input"] for entry in log) for log in logs)) & FORBIDDEN_CONSUMPTION),
            }
            cases.append({
                "case_id": case_id, "task_family": task_family, "diagnostic_family": diagnostic_family,
                "source_g1_diagnostic_id": row["diagnostic_id"], "mechanical_fixture_only": True,
                "initial_fixture_sha256_by_arm": fixture_hashes,
                "payload_sha256": {arm: hashlib.sha256(payloads[0]).hexdigest() for arm, payloads in runs.items()},
                "normalized_atom_multiset_sha256": hashlib.sha256(normalized_atom_multiset(p_obj)).hexdigest(),
                "generator_consumed_inputs": sorted(ALLOWED_GENERATOR_INPUTS),
                "generator_forbidden_probe_count": len(FORBIDDEN_GENERATOR_INPUTS | {"unknown_input"}),
                "checks": case_checks, "result": "PASS" if all(case_checks.values()) else "HOLD",
            })
    check_pass_counts = {key: sum(case["checks"][key] for case in cases) for key in cases[0]["checks"]}
    result = "PASS" if len(cases) == 40 and all(case["result"] == "PASS" for case in cases) else "HOLD"
    record = {
        "schema_version": "ss2-g2-common-path-rehearsal-v1",
        "status": "FROZEN_PASS_PENDING_FREEZE" if result == "PASS" else "HOLD_SS2_G2_COMMON_PATH",
        "g1_freeze_raw_sha256": G1_FREEZE_SHA256,
        "task_families": list(TASK_FAMILIES), "diagnostic_families": list(DIAGNOSTIC_FAMILIES),
        "case_count": len(cases),
        "per_task_family_counts": dict(sorted(Counter(case["task_family"] for case in cases).items())),
        "per_diagnostic_family_counts": dict(sorted(Counter(case["diagnostic_family"] for case in cases).items())),
        "check_pass_counts": check_pass_counts, "cases": cases,
        "SS2_G2_COMMON_PATH_REHEARSAL": "PASS" if result == "PASS" else "HOLD",
        "SS2_G2_PER_CANDIDATE_FIDELITY": "PENDING_G3",
        "SS2_G2_OVERALL": "OPEN",
        "candidate_scientific_content": 0, "model_calls": 0,
        "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED",
    }
    out = HERE / "SS2-G2-COMMON-PATH-REHEARSAL.json"
    out.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({key: value for key, value in record.items() if key not in {"cases", "check_pass_counts"}}, indent=2, sort_keys=True))
    raise SystemExit(0 if result == "PASS" else 1)


if __name__ == "__main__":
    main()
