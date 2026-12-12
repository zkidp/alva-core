#!/usr/bin/env python3
"""SS2 population R1 construction with repaired S04/S06 semantics."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


DOMAIN = "ALVA-V2-SS2-POPULATION-R1"
DERIVATION_FREEZE_SHA256 = "3249d8c4127cbeaab8e197a3438cf2c2c6fb55f56f95e2e3ffeb905cbe9058f8"


def digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def derive(seed: str, label: str, low: int = 4, width: int = 31) -> int:
    return low + int(digest(seed + "\n" + label)[:16], 16) % width


def study_seed(implementation_freeze_sha256: str) -> str:
    return digest("\n".join([DOMAIN, DERIVATION_FREEZE_SHA256, implementation_freeze_sha256, "SS2-V2", "R1"]))


def candidate_seed(study: str, revision: str, stratum: int, index: int, implementation_freeze_sha256: str) -> tuple[str, str]:
    if study != "SS2-V2" or revision != "R1" or not 1 <= stratum <= 8 or not 0 <= index < 22:
        raise SystemExit("HOLD_SS2_V2_R1_SEED_INPUT_INVALID")
    seed = study_seed(implementation_freeze_sha256)
    return seed, digest(seed + "\n" + str(stratum) + "\n" + f"{index:06d}")


def load_base(repo: Path):
    path = repo / "studies/alva-substrate-studies-v2/pre-entropy/generator/construction_builder.py"
    spec = importlib.util.spec_from_file_location("frozen_v2_construction", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def bool_fn(name: str, params: list[str], body: str) -> str:
    values = " ".join(f"(param {item} (prim i64))" for item in params)
    return f"(fn {name} (params {values}) (returns (prim bool))\n  (pure)\n  (body {body}))"


def i64_fn(name: str, params: list[str], body: str, pre: list[str] | None = None, inv: list[str] | None = None) -> str:
    values = " ".join(f"(param {item} (prim i64))" for item in params)
    parts = [f"(fn {name} (params {values}) (returns (prim i64))", "  (pure)"]
    parts += [f"  (pre {item})" for item in (pre or [])]
    parts += [f"  (inv {item})" for item in (inv or [])]
    parts.append(f"  (body {body}))")
    return "\n".join(parts)


def s04(base, target: int, reference: bool):
    suffix = "v1" if reference else "v0"
    guard = f"contract_guard_{suffix}"
    threshold = 0 if reference else -1
    inc = target if reference else target - 1
    logic = base.module("demo.logic", [guard, "compute"], [
        bool_fn(guard, ["x"], f"(>= (ref x) (int {threshold}))"),
        i64_fn("compute", ["x"], f"(+ (ref x) (int {inc}))",
               pre=["(>= (ref x) (int 0))", f"(call {guard} (ref x))"]),
    ])
    bridge = base.module("demo.bridge", ["forward"], [
        i64_fn("forward", ["x"], "(call demo.logic.compute (ref x))",
               pre=[f"(call demo.logic.{guard} (ref x))"]),
    ], deps=["demo.logic"])
    app = base.module("demo.app", ["run"], [base.fn("run", [], "(call demo.bridge.forward (int 0))")], deps=["demo.bridge"])
    details = {
        "entry_function": "demo.logic.compute", "behavior_source": "demo.logic.compute",
        "behavior_sources": ["demo.logic.compute"], "expected_increment": inc,
        "root_projection": {"pre_entity": "demo.logic.contract_guard_v0", "post_entity": "demo.logic.contract_guard_v1", "operation": "change_contract"},
        "dependent_entities": ["demo.logic.compute", "demo.bridge.forward"],
        "structural_required": {"function": "demo.logic.compute", "arity": 1, "effect": "pure", "pre_literal": 0},
        "graph_motif": {"nodes": [f"demo.logic.{guard}", "demo.bridge.forward", "demo.app.run"],
                        "edges": [["demo.app.run", "demo.bridge.forward"], ["demo.bridge.forward", f"demo.logic.{guard}"]],
                        "changed_node": f"demo.logic.{guard}", "mechanically_impacted_nodes": ["demo.bridge.forward", "demo.app.run"]},
        "family_contract": {"operation_family": "cross_module_contract_coordination", "implemented_operations": ["change_contract", "update_dependents"],
                            "module_count": 3, "definition": f"demo.logic.{guard}", "signature_arity": 1, "effect": "pure", "cross_module": True},
    }
    return {"demo.logic": logic, "demo.bridge": bridge, "demo.app": app}, details


def s06(base, target: int, reference: bool):
    suffix = "v1" if reference else "v0"
    predicate = f"state_invariant_{suffix}"
    threshold = 0 if reference else -1
    inc = target if reference else target - 1
    logic = base.module("demo.logic", [predicate, "make_state", "rebalance", "compute"], [
        bool_fn(predicate, ["balance", "reserve"], f"(>= (+ (ref balance) (ref reserve)) (int {threshold}))"),
        i64_fn("make_state", ["balance", "reserve"], "(+ (ref balance) (ref reserve))",
               inv=[f"(call {predicate} (ref balance) (ref reserve))"]),
        i64_fn("rebalance", ["balance", "reserve"], "(+ (ref balance) (ref reserve))",
               inv=[f"(call {predicate} (ref balance) (ref reserve))"]),
        i64_fn("compute", ["x"], f"(call rebalance (call make_state (ref x) (int {inc})) (int 0))",
               pre=["(>= (ref x) (int 0))"]),
    ])
    app = base.module("demo.app", ["run"], [base.fn("run", [], "(call demo.logic.compute (int 0))")], deps=["demo.logic"])
    details = {
        "entry_function": "demo.logic.compute", "behavior_source": "demo.logic.compute",
        "behavior_sources": ["demo.logic.compute"], "expected_increment": inc,
        "root_projection": {"pre_entity": "demo.logic.state_invariant_v0", "post_entity": "demo.logic.state_invariant_v1", "operation": "change_invariant"},
        "dependent_entities": ["demo.logic.make_state", "demo.logic.rebalance"],
        "structural_required": {"function": "demo.logic.compute", "arity": 1, "effect": "pure", "pre_literal": 0},
        "graph_motif": {"nodes": [f"demo.logic.{predicate}", "demo.logic.make_state", "demo.logic.rebalance", "demo.logic.compute", "demo.app.run"],
                        "edges": [["demo.logic.make_state", f"demo.logic.{predicate}"], ["demo.logic.rebalance", f"demo.logic.{predicate}"],
                                  ["demo.logic.compute", "demo.logic.make_state"], ["demo.logic.compute", "demo.logic.rebalance"], ["demo.app.run", "demo.logic.compute"]],
                        "changed_node": f"demo.logic.{predicate}", "mechanically_impacted_nodes": ["demo.logic.make_state", "demo.logic.rebalance", "demo.logic.compute", "demo.app.run"]},
        "family_contract": {"operation_family": "multi_site_state_invariant", "implemented_operations": ["change_invariant", "update_dependents"],
                            "module_count": 2, "definition": f"demo.logic.{predicate}", "signature_arity": 2, "effect": "pure", "cross_module": False},
    }
    return {"demo.logic": logic, "demo.app": app}, details


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("control", "candidate"), required=True)
    parser.add_argument("--templates", type=Path, required=True)
    parser.add_argument("--stratum", type=int, required=True)
    parser.add_argument("--index", type=int, required=True)
    parser.add_argument("--implementation-freeze-sha256")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = next(parent for parent in Path(__file__).resolve().parents if (parent / ".git").exists() or (parent / ".git").is_file())
    base = load_base(repo)
    if args.mode == "candidate":
        if not args.implementation_freeze_sha256:
            raise SystemExit("HOLD_SS2_V2_R1_IMPLEMENTATION_FREEZE_REQUIRED")
        study, seed = candidate_seed("SS2-V2", "R1", args.stratum, args.index, args.implementation_freeze_sha256)
    else:
        study, seed = None, digest(DOMAIN + "\nPERMANENTLY-EXCLUDED-CONTROL\n" + str(args.stratum))
    target = derive(seed, "target")
    if args.stratum == 4:
        p0, _ = s04(base, target, False); reference, details = s04(base, target, True)
    elif args.stratum == 6:
        p0, _ = s06(base, target, False); reference, details = s06(base, target, True)
    else:
        p0, _ = base.sequential_family("SS2-V2", args.stratum, target, False)
        reference, details = base.sequential_family("SS2-V2", args.stratum, target, True)
        details["root_projection"] = {"pre_entity": "demo.logic.compute", "post_entity": details["entry_function"],
                                      "operation": "+".join(op for op in details["family_contract"]["implemented_operations"] if not op.startswith("update_"))}
        details["dependent_entities"] = sorted(set(details["graph_motif"]["nodes"]) - {details["entry_function"], "demo.logic.compute"})
    base.write_project(args.output / "P0", p0)
    base.write_project(args.output / "reference", reference)
    templates = json.loads(args.templates.read_text(encoding="utf-8"))["families"]
    family = next(item for item in templates if item["study"] == "SS2-V2" and item["stratum"] == args.stratum)
    transform = {
        "schema_version": "alva-v2-ss2-population-r1-transform-v1", "candidate_id": f"SS2-V2R1-S{args.stratum:02d}-C{args.index:03d}",
        "study": "SS2-V2", "population_revision": "R1", "stratum": args.stratum, "index": args.index,
        "family": family["family"], "motif": family["motif"], "toy_permanently_excluded": args.mode == "control",
        "candidate_seed_sha256": seed if args.mode == "candidate" else None, "control_seed_sha256": seed if args.mode == "control" else None,
        "study_seed_sha256": study, "target": target, **details,
        "obligations": ["project_check_passes", "family_structural_contract_holds", "independent_behavioral_oracle_holds", "treatment_fidelity_holds"],
    }
    (args.output / "TRANSFORMATION.json").write_text(json.dumps(transform, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
