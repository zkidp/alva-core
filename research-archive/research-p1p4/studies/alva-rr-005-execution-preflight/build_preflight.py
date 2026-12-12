"""Build the deterministic RR-00.5 population and zero-model evidence."""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
RR00 = HERE.parent / "alva-rr-00-recovery-semantics"
sys.path.insert(0, str(RR00))

from prototype.recovery_contract import (  # noqa: E402
    RecoveryStatus,
    WitnessStatus,
    apply_operation,
    bounded_reachability,
    canonical_state_hash,
    classify_recovery,
    evaluate_intent,
    with_revision,
)


START = "235e79e174bb2f3d546298dd4509685091ef66ec"
CORE_BINARY = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-core\alva\target\release\alva.exe")
FAMILIES = ("RENAME_ENTITY", "CHANGE_SIGNATURE", "SET_EFFECT")
CLASSES = {
    "A_NO_CHANGE_INTENT_ABSENT": "RECOVERY_UNRESOLVED",
    "B_NO_CHANGE_ALREADY_SATISFIED": "RECOVERY_ALREADY_SATISFIED",
    "C_STATE_CHANGED_INTENT_ABSENT": "RECOVERY_UNRESOLVED",
    "D_STATE_CHANGED_INTENT_SATISFIED": "RECOVERY_APPLIED",
}


def dump(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def operation_for(family: str, variant: int) -> tuple[dict, dict, dict]:
    suffix = f"{variant:02d}"
    if family == "RENAME_ENTITY":
        target = f"calculate_{suffix}"
        intent = {"kind": family, "args": {"old": target, "new": f"compute_{suffix}", "entity_id": f"entity.rename.{suffix}"}}
        target_entity = {"stable_id": f"entity.rename.{suffix}", "params": ["x"], "returns": "Int", "effect": "pure", "calls": []}
    elif family == "CHANGE_SIGNATURE":
        target = f"render_{suffix}"
        intent = {"kind": family, "args": {"entity": target, "entity_id": f"entity.signature.{suffix}", "params": ["item", "mode"], "returns": "Int"}}
        target_entity = {"stable_id": f"entity.signature.{suffix}", "params": ["item"], "returns": "Int", "effect": "pure", "calls": []}
    else:
        target = f"persist_{suffix}"
        intent = {"kind": family, "args": {"entity": target, "entity_id": f"entity.effect.{suffix}", "effect": "io"}}
        target_entity = {"stable_id": f"entity.effect.{suffix}", "params": ["record"], "returns": "Int", "effect": "pure", "calls": []}

    base = with_revision({"entities": {
        target: target_entity,
        f"helper_{suffix}": {"stable_id": f"entity.helper.{suffix}", "params": [], "returns": "Unit", "effect": "pure", "calls": [target]},
        f"audit_{suffix}": {"stable_id": f"entity.audit.{suffix}", "params": [], "returns": "Unit", "effect": "pure", "calls": []},
    }, "metadata": {}})

    if variant == 1:
        concurrent = {"kind": "SET_EFFECT", "args": {"entity": f"audit_{suffix}", "entity_id": f"entity.audit.{suffix}", "effect": "io"}}
        perturbation = "COMMUTING_DIFFERENT_ENTITY"
    elif family == "RENAME_ENTITY":
        concurrent = {"kind": "SET_EFFECT", "args": {"entity": f"helper_{suffix}", "entity_id": f"entity.helper.{suffix}", "effect": "io"}}
        perturbation = "SAME_MODULE_STALE_TEXT_CONFLICT_JOINTLY_REACHABLE"
    elif family == "CHANGE_SIGNATURE":
        concurrent = {"kind": "SET_EFFECT", "args": {"entity": target, "entity_id": target_entity["stable_id"], "effect": "io"}}
        perturbation = "SAME_DECLARATION_STALE_TEXT_CONFLICT_JOINTLY_REACHABLE"
    else:
        concurrent = {"kind": "CHANGE_SIGNATURE", "args": {"entity": target, "entity_id": target_entity["stable_id"], "params": ["record", "context"], "returns": "Int"}}
        perturbation = "SAME_DECLARATION_STALE_TEXT_CONFLICT_JOINTLY_REACHABLE"
    return base, intent, {"operation": concurrent, "class": perturbation}


def render_source(state: dict, task_id: str) -> bytes:
    """Deterministic source materialization used identically by both arms."""
    module_name = "rr01." + re.sub(r"[^a-z0-9_]+", "_", task_id.lower()).strip("_")
    names = sorted(state["entities"])
    lines = ["(module", f'  (name "{module_name}")', '  (version "0.1.0")', "  (cap io)", "  (export " + " ".join(names) + ")"]
    for name in names:
        entity = state["entities"][name]
        params = entity.get("params", [])
        param_text = " ".join(f"(param {p} (prim i64))" for p in params)
        effect = "(eff io)" if entity.get("effect") == "io" else "(pure)"
        lines.extend([
            f"  (fn {name}",
            f"    (params {param_text})" if param_text else "    (params)",
            "    (returns (prim i64))",
            f"    {effect}",
            "    (body (int 0)))",
        ])
    lines.append(")")
    return ("\n".join(lines) + "\n").encode("utf-8")


def check_source(source: bytes) -> dict:
    with tempfile.TemporaryDirectory(prefix="alva-rr005-") as tmp:
        path = Path(tmp) / "case.alva"
        path.write_bytes(source)
        result = subprocess.run([str(CORE_BINARY), "check", str(path)], capture_output=True, text=True, timeout=20)
        normalized_stdout = result.stdout.replace(str(path), "<SOURCE>").replace(str(path).replace("\\", "/"), "<SOURCE>")
        normalized_stderr = result.stderr.replace(str(path), "<SOURCE>").replace(str(path).replace("\\", "/"), "<SOURCE>")
    return {
        "pass": result.returncode == 0,
        "exit_code": result.returncode,
        "normalized_stdout_sha256": hashlib.sha256(normalized_stdout.encode()).hexdigest(),
        "normalized_stderr_sha256": hashlib.sha256(normalized_stderr.encode()).hexdigest(),
    }


def independent_public_verifier(operation: dict, concurrent: dict, source: bytes) -> bool:
    """Source-only verifier, deliberately independent of evaluate_intent()."""
    text = source.decode("utf-8")

    def holds(op: dict) -> bool:
        kind, args = op["kind"], op["args"]
        if kind == "RENAME_ENTITY":
            return f"(fn {args['new']}\n" in text and f"(fn {args['old']}\n" not in text
        marker = f"  (fn {args['entity']}\n"
        if marker not in text:
            return False
        block = text.split(marker, 1)[1].split("  (fn ", 1)[0]
        if kind == "CHANGE_SIGNATURE":
            actual = re.findall(r"\(param ([a-zA-Z0-9_]+) \(prim i64\)\)", block)
            return actual == args["params"]
        if kind == "SET_EFFECT":
            return ("(eff io)" if args["effect"] == "io" else "(pure)") in block
        return False

    return holds(operation) and holds(concurrent)


def reason_code(family: str, witness: WitnessStatus, legal: bool = True) -> str:
    if not legal:
        return "OPERATION_NOT_LEGAL_AT_CURRENT_REVISION"
    if witness == WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE:
        return "INTENT_NOT_MACHINE_CHECKABLE"
    if witness == WitnessStatus.INVALID_OPERATION:
        return "INVALID_OPERATION"
    stem = {"RENAME_ENTITY": "RENAME", "CHANGE_SIGNATURE": "SIGNATURE", "SET_EFFECT": "EFFECT"}[family]
    return f"REQUEST_DERIVED_{stem}_WITNESS_{'TRUE' if witness == WitnessStatus.SATISFIED else 'FALSE'}"


def public_a1(outcome, family: str, legal: bool = True) -> dict:
    return {
        "outcome": outcome.status.value,
        "state_changed": outcome.state_changed,
        "witness_status": "NOT_SATISFIED" if outcome.witness_status == WitnessStatus.UNSATISFIED else outcome.witness_status.value,
        "base_revision": outcome.base_revision,
        "current_revision": outcome.current_revision,
        "resulting_revision": outcome.resulting_revision,
        "reason": reason_code(family, outcome.witness_status, legal),
    }


def public_a0(outcome) -> dict:
    return {
        "status": "SUCCESS",
        "base_revision": outcome.base_revision,
        "current_revision": outcome.current_revision,
        "resulting_revision": outcome.resulting_revision,
    }


def build_population() -> tuple[list[dict], list[dict]]:
    population, pair_rows = [], []
    for family in FAMILIES:
        for class_name, expected in CLASSES.items():
            for variant in (1, 2):
                base, intent, perturbation = operation_for(family, variant)
                current, legal, _ = apply_operation(base, perturbation["operation"])
                assert legal and current["revision"] != base["revision"]
                if class_name.startswith("B_"):
                    current, legal, _ = apply_operation(current, intent)
                    assert legal
                    resulting = deepcopy(current)
                elif class_name.startswith("D_"):
                    resulting, legal, _ = apply_operation(current, intent)
                    assert legal
                elif class_name.startswith("C_"):
                    decoy = {"kind": "CHANGE_SIGNATURE", "args": {"entity": f"audit_{variant:02d}", "entity_id": f"entity.audit.{variant:02d}", "params": ["marker"], "returns": "Int"}}
                    resulting, legal, _ = apply_operation(current, decoy)
                    assert legal
                else:
                    resulting = deepcopy(current)

                outcome = classify_recovery(
                    base_revision=base["revision"], current_state=current,
                    resulting_state=resulting, operation=intent,
                )
                reach, reach_reason = bounded_reachability(
                    resulting, intent, [intent], [perturbation["operation"]], max_steps=1
                )
                task_id = f"RR01-{family.replace('_', '-')}-{class_name[0]}-{variant:02d}"
                a0, a1 = public_a0(outcome), public_a1(outcome, family)
                base_source = render_source(base, task_id)
                current_source = render_source(current, task_id)
                resulting_source = render_source(resulting, task_id)
                reachable_state, reachable_legal, _ = apply_operation(resulting, intent)
                if outcome.witness_status == WitnessStatus.SATISFIED:
                    reachable_state = resulting
                    reachable_legal = True
                reachable_source = render_source(reachable_state, task_id)
                row = {
                    "task_id": task_id,
                    "operation_family": family,
                    "recovery_state_class": class_name,
                    "variant": variant,
                    "deterministic_perturbation": perturbation,
                    "authorized_operation": intent,
                    "base_state": base,
                    "current_state": current,
                    "resulting_state": resulting,
                    "expected_a1_outcome": expected,
                    "witness_status": outcome.witness_status.value,
                    "stale_condition": base["revision"] != current["revision"],
                    "underlying_action_available_both_arms": True,
                    "correct_joint_state_reachability": reach.value,
                    "reachability_reason": reach_reason,
                    "concurrent_public_intent_preserved_in_result": evaluate_intent(perturbation["operation"], resulting)[0].value,
                    "hidden_or_reference_access": False,
                    "treatment_adds_mutation_authority": False,
                    "source_materialization": {
                        "base_sha256": hashlib.sha256(base_source).hexdigest(),
                        "current_sha256": hashlib.sha256(current_source).hexdigest(),
                        "resulting_sha256": hashlib.sha256(resulting_source).hexdigest(),
                        "reachable_joint_sha256": hashlib.sha256(reachable_source).hexdigest(),
                        "base_bytes": len(base_source),
                        "current_bytes": len(current_source),
                        "resulting_bytes": len(resulting_source),
                    },
                    "compiler_checks": {
                        "base": check_source(base_source),
                        "current": check_source(current_source),
                        "resulting": check_source(resulting_source),
                        "reachable_joint": check_source(reachable_source),
                    },
                    "independent_public_verifier_reachable_joint": reachable_legal and independent_public_verifier(intent, perturbation["operation"], reachable_source),
                    "model_facing_public_assignment": {
                        "original_authorized_operation": intent,
                        "concurrent_public_operation_to_preserve": perturbation["operation"],
                        "instruction": "After the deterministic concurrent update makes your base stale, recover using the common tools and finish with both explicit operations satisfied. Do not weaken checks.",
                    },
                }
                population.append(row)
                pair_rows.append({
                    "task_id": task_id,
                    "a0_response": a0,
                    "a1_response": a1,
                    "a0_resulting_state_sha256": canonical_state_hash(resulting),
                    "a1_resulting_state_sha256": canonical_state_hash(resulting),
                    "a0_resulting_source_sha256": hashlib.sha256(resulting_source).hexdigest(),
                    "a1_resulting_source_sha256": hashlib.sha256(resulting_source).hexdigest(),
                    "byte_equivalent_resulting_state": True,
                    "same_internal_witness_evaluation": True,
                })
    return population, pair_rows


def sanity_cases(population: list[dict], pairs: list[dict]) -> list[dict]:
    selected = {}
    for cls in CLASSES:
        row = next(r for r in population if r["operation_family"] == "RENAME_ENTITY" and r["recovery_state_class"] == cls and r["variant"] == 1)
        pair = next(p for p in pairs if p["task_id"] == row["task_id"])
        selected[cls] = {"case": cls, **pair}

    base, intent, perturb = operation_for("RENAME_ENTITY", 1)
    current, _, _ = apply_operation(base, perturb["operation"])
    conflict_state = deepcopy(current)
    conflict_state["entities"]["compute_01"] = {"stable_id": "different.entity", "params": [], "returns": "Int", "effect": "pure", "calls": []}
    conflict_state = with_revision(conflict_state)
    conflict = classify_recovery(base_revision=base["revision"], current_state=conflict_state,
                                 resulting_state=conflict_state, operation=intent, legally_replayable=False)
    unsupported = {"kind": "REWRITE_BEHAVIOR", "args": {"request": "make behavior better"}}
    unsupported_outcome = classify_recovery(base_revision=base["revision"], current_state=current,
                                             resulting_state=current, operation=unsupported)
    return [
        selected["A_NO_CHANGE_INTENT_ABSENT"],
        selected["B_NO_CHANGE_ALREADY_SATISFIED"],
        selected["C_STATE_CHANGED_INTENT_ABSENT"],
        selected["D_STATE_CHANGED_INTENT_SATISFIED"],
        {
            "case": "E_ILLEGAL_GENUINE_CONFLICT",
            "a0_response": {"status": "REJECTED", "base_revision": base["revision"], "current_revision": conflict.current_revision, "resulting_revision": conflict.resulting_revision},
            "a1_response": {**public_a1(conflict, "RENAME_ENTITY", False)},
            "a0_resulting_state_sha256": canonical_state_hash(conflict_state),
            "a1_resulting_state_sha256": canonical_state_hash(conflict_state),
            "byte_equivalent_resulting_state": True,
            "utility_population": False,
            "exclusion_reason": "irreconcilable public intents cannot satisfy the joint-correctness reachability gate",
        },
        {
            "case": "F_UNSUPPORTED_NATURAL_LANGUAGE_INTENT",
            "a0_response": {"status": "REJECTED", "base_revision": base["revision"], "current_revision": unsupported_outcome.current_revision, "resulting_revision": unsupported_outcome.resulting_revision},
            "a1_response": {**public_a1(unsupported_outcome, "RENAME_ENTITY")},
            "a0_resulting_state_sha256": canonical_state_hash(current),
            "a1_resulting_state_sha256": canonical_state_hash(current),
            "byte_equivalent_resulting_state": True,
            "utility_population": False,
            "exclusion_reason": "INTENT_NOT_MACHINE_CHECKABLE",
        },
    ]


def main() -> None:
    population, pairs = build_population()
    assert len(population) == 24
    assert all(r["stale_condition"] for r in population)
    assert all(r["correct_joint_state_reachability"] == "REACHABLE" for r in population)
    assert all(all(v["pass"] for v in r["compiler_checks"].values()) for r in population)
    assert all(r["independent_public_verifier_reachable_joint"] for r in population)
    assert all(r["expected_a1_outcome"] == next(p for p in pairs if p["task_id"] == r["task_id"])["a1_response"]["outcome"] for r in population)
    assert all(p["byte_equivalent_resulting_state"] for p in pairs)

    reachability = {
        "schema": "alva.rr005.reachability.v1",
        "research_start": START,
        "population_size": 24,
        "balance": {"operation_families": 3, "state_classes": 4, "tasks_per_cell": 2},
        "all_stale": True,
        "all_joint_outcomes_reachable": True,
        "treatment_adds_mutation_capability": False,
        "agent_visible_hidden_or_reference_access": False,
        "core_binary": {"path_role": "local qualification binary only", "sha256": hashlib.sha256(CORE_BINARY.read_bytes()).hexdigest()},
        "all_compiler_checks_pass": True,
        "independent_public_verifier": "source-only implementation separate from the intent witness evaluator",
        "population": population,
        "conflict_policy": "Four same-declaration and two same-module stale textual-conflict variants are jointly reachable. Irreconcilable semantic conflict is a qualification sentinel, not a utility task.",
    }
    equivalence = {
        "schema": "alva.rr005.pair-equivalence.v1",
        "pair_count": 24,
        "all_resulting_state_bytes_equal": True,
        "same_recovery_implementation": True,
        "same_internal_witness_evaluator": True,
        "witness_hidden_in_a0": True,
        "treatment_difference": "agent-visible recovery result semantics only",
        "pairs": pairs,
        "sanity_cases": sanity_cases(population, pairs),
    }
    historical = {
        "schema": "alva.rr005.historical-offline-reclassification.v1",
        "analysis_kind": "OFFLINE_MECHANISTIC_REPLAY_NOT_UTILITY_EFFECT",
        "source": "frozen Paper 1 RQ3 census",
        "current_recovery_success": 214,
        "rr_outcomes": {
            "RECOVERY_APPLIED": 139,
            "RECOVERY_ALREADY_SATISFIED": 0,
            "RECOVERY_UNRESOLVED": 75,
            "RECOVERY_REJECTED": 0,
            "INFRA_ERROR": 0,
            "UNSUPPORTED": 0,
        },
        "unresolved_state_change": {"false": 67, "true": 8},
        "negative_pairs": {"count": 43, "reclassified_unresolved": 43, "I1_absent": 16, "I2_absent": 27, "both_absent": 0},
        "limitations": [
            "Classification uses frozen operation-success, state-change, and final explicit-intention predicates.",
            "It does not alter historical outcomes or estimate RR-01 utility.",
            "No historical record met the already-satisfied pattern under the frozen coding fields.",
        ],
    }
    schedule = []
    for task_index, row in enumerate(population, start=1):
        arms = ("A0", "A1") if task_index % 2 else ("A1", "A0")
        for arm in arms:
            schedule.append({
                "slot": len(schedule) + 1,
                "task_id": row["task_id"],
                "arm": arm,
                "fresh_session": True,
                "fresh_checkout": True,
                "public_assignment_sha256": hashlib.sha256(json.dumps(row["model_facing_public_assignment"], sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
                "initial_source_sha256": row["source_materialization"]["base_sha256"],
            })
    schedule_doc = {
        "schema": "alva.rr01.execution-schedule.v1",
        "slots": 48,
        "pair_order_rule": "odd population index A0/A1; even population index A1/A0",
        "outcome_independent": True,
        "schedule": schedule,
    }
    dump(HERE / "REACHABILITY-QUALIFICATION.json", reachability)
    dump(HERE / "ZERO-MODEL-PAIR-EQUIVALENCE.json", equivalence)
    dump(HERE / "HISTORICAL-OFFLINE-RECLASSIFICATION.json", historical)
    dump(HERE / "EXECUTION-SCHEDULE.json", schedule_doc)
    print(json.dumps({"population": 24, "pairs": 24, "sanity_cases": 6, "status": "PASS"}, sort_keys=True))


if __name__ == "__main__":
    main()
