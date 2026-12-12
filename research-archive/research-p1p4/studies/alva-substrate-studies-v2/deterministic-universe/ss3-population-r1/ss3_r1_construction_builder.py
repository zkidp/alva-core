#!/usr/bin/env python3
"""Deterministic construction path for the fresh SS3-V2 R1 population."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


DOMAIN = "ALVA-V2-SS3-POPULATION-R1"
DERIVATION_FREEZE_SHA256 = "7a2d1aca877213dc96cfcf0781c5a88fbcae02cca2dce085026e584a876f284e"
FAMILIES = {
    1: "disjoint_field_commute",
    2: "disjoint_function_commute",
    3: "dependency_preserving_commute",
    4: "independent_reorder_commute",
    5: "same_field_conflict",
    6: "rename_edit_conflict",
    7: "signature_callsite_conflict",
    8: "effect_contract_conflict",
}


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def derive(seed: str, label: str, low: int, width: int) -> int:
    return low + int(sha(seed + "\n" + label)[:16], 16) % width


def seeds(stratum: int, index: int, implementation_freeze_sha256: str) -> tuple[str, str]:
    study_seed = sha(DERIVATION_FREEZE_SHA256 + "\n" + implementation_freeze_sha256 + "\nSS3-V2\nR1")
    return study_seed, sha(study_seed + "\n" + str(stratum) + "\n" + f"{index:06d}")


def fn(name: str, params: list[str], body: str, *, effect: str = "pure", pre: int | None = 0) -> str:
    rendered = " ".join(f"(param {item} (prim i64))" for item in params)
    lines = [f"  (fn {name} (params {rendered}) (returns (prim i64))", f"    ({'eff io' if effect == 'io' else 'pure'})"]
    if pre is not None:
        lines.append(f"    (pre (>= (ref x) (int {pre})))")
    lines.append(f"    (body {body}))")
    return "\n".join(lines)


def module(name: str, exports: list[str], forms: list[str], *, deps: list[str] | None = None, cap: bool = False) -> str:
    lines = ["(module", f'  (name "{name}")', '  (version "0.1.0")']
    lines.extend(f'  (dep "{item}" "0.1.0")' for item in (deps or []))
    if cap:
        lines.append("  (cap io)")
    lines.append("  (export " + " ".join(exports) + ")")
    lines.extend(forms)
    lines.append(")")
    return "\n".join(lines) + "\n"


def project(logic: str, app: str) -> dict[str, str]:
    return {"demo.logic": logic, "demo.app": app}


def write_project(root: Path, modules: dict[str, str]) -> None:
    (root / "src").mkdir(parents=True, exist_ok=True)
    rows = []
    for name, source in modules.items():
        filename = name.rsplit(".", 1)[-1] + ".alva"
        (root / "src" / filename).write_bytes(source.encode("utf-8"))
        rows.append(f'"{name}" = "src/{filename}"')
    manifest = '[project]\nname = "demo"\n\n[modules]\n' + "\n".join(rows) + "\n"
    (root / "alva.toml").write_bytes(manifest.encode("utf-8"))


def simple_app(function: str = "compute", args: list[int] | None = None, *, effect: str = "pure", cap: bool = False) -> str:
    values = " ".join(f"(int {item})" for item in (args or [0]))
    return module("demo.app", ["run"], [fn("run", [], f"(call demo.logic.{function} {values})", effect=effect, pre=None)], deps=["demo.logic"], cap=cap)


def s01(left: int, right: int) -> dict[str, str]:
    pair = "  (type Pair (record (field left (prim i64)) (field right (prim i64))))"
    make = "  (fn make_pair (params) (returns Pair)\n    (pure)\n    (body (record Pair (left (int %d)) (right (int %d)))))" % (left, right)
    total = "  (fn pair_total (params (param p Pair)) (returns (prim i64))\n    (pure)\n    (body (+ (field (ref p) \"left\") (field (ref p) \"right\"))))"
    compute = fn("compute", ["x"], "(+ (ref x) (call pair_total (call make_pair)))")
    return project(module("demo.logic", ["Pair", "make_pair", "pair_total", "compute"], [pair, make, total, compute]), simple_app())


def component_project(names: tuple[str, str], left: int, right: int, dependent: bool = False) -> dict[str, str]:
    first, second = names
    first_body = f"(+ (ref x) (int {left}))"
    forms = [fn(first, ["x"], first_body)]
    if dependent:
        forms.append(fn("dependent_part", ["x"], f"(call {first} (ref x))"))
        left_call = "(call dependent_part (ref x))"
    else:
        left_call = f"(call {first} (ref x))"
    forms.append(fn(second, [], f"(int {right})", pre=None))
    forms.append(fn("compute", ["x"], f"(+ {left_call} (call {second}))"))
    exports = [first] + (["dependent_part"] if dependent else []) + [second, "compute"]
    return project(module("demo.logic", exports, forms), simple_app())


def s05(base: int, contributions: list[int]) -> dict[str, str]:
    expression = f"(+ (ref x) (int {base}))"
    for value in contributions:
        expression = f"(+ {expression} (int {value}))"
    return project(module("demo.logic", ["compute"], [fn("compute", ["x"], expression)]), simple_app())


def s06(name: str, value: int) -> dict[str, str]:
    return project(module("demo.logic", [name], [fn(name, ["x"], f"(+ (ref x) (int {value}))")]), simple_app(name))


def s07(arity: int, caller_input: int, base: int, default: int = 0) -> dict[str, str]:
    params = ["x"] if arity == 1 else ["x", "bias"]
    body = f"(+ (ref x) (int {base}))" if arity == 1 else f"(+ (+ (ref x) (ref bias)) (int {base}))"
    args = [caller_input] if arity == 1 else [caller_input, default]
    return project(module("demo.logic", ["compute"], [fn("compute", params, body)]), simple_app(args=args))


def s08(effect: str, pre: int, call_input: int, base: int) -> dict[str, str]:
    cap = effect == "io"
    logic = module("demo.logic", ["compute"], [fn("compute", ["x"], f"(+ (ref x) (int {base}))", effect=effect, pre=pre)], cap=cap)
    return project(logic, simple_app(args=[call_input], effect=effect, cap=cap))


def states_for(stratum: int, seed: str) -> tuple[dict[str, dict[str, str]], dict]:
    d1 = derive(seed, "writer-1", 4, 13)
    d2 = derive(seed, "writer-2", 18, 13)
    base = 3
    if stratum == 1:
        states = {"P0": s01(2, 3), "T1": s01(d1, 3), "T2": s01(2, d2), "T1_T2": s01(d1, d2), "T2_T1": s01(d1, d2), "Tstar": s01(d1, d2)}
    elif stratum == 2:
        states = {"P0": component_project(("left_part", "right_part"), 2, 3), "T1": component_project(("left_part", "right_part"), d1, 3), "T2": component_project(("left_part", "right_part"), 2, d2), "T1_T2": component_project(("left_part", "right_part"), d1, d2), "T2_T1": component_project(("left_part", "right_part"), d1, d2), "Tstar": component_project(("left_part", "right_part"), d1, d2)}
    elif stratum == 3:
        states = {"P0": component_project(("base_part", "offset"), 2, 3, True), "T1": component_project(("base_part", "offset"), d1, 3, True), "T2": component_project(("base_part", "offset"), 2, d2, True), "T1_T2": component_project(("base_part", "offset"), d1, d2, True), "T2_T1": component_project(("base_part", "offset"), d1, d2, True), "Tstar": component_project(("base_part", "offset"), d1, d2, True)}
    elif stratum == 4:
        states = {"P0": component_project(("first_component", "second_component"), 2, 3), "T1": component_project(("first_component", "second_component"), d1, 3), "T2": component_project(("first_component", "second_component"), 2, d2), "T1_T2": component_project(("first_component", "second_component"), d1, d2), "T2_T1": component_project(("first_component", "second_component"), d1, d2), "Tstar": component_project(("first_component", "second_component"), d1, d2)}
    elif stratum == 5:
        states = {"P0": s05(base, []), "T1": s05(base, [d1]), "T2": s05(base, [d2]), "T1_T2": s05(base, [d2]), "T2_T1": s05(base, [d1]), "Tstar": s05(base, [d1, d2])}
    elif stratum == 6:
        edited = derive(seed, "edited-behavior", 8, 23)
        states = {"P0": s06("old_name", base), "T1": s06("new_name", base), "T2": s06("old_name", edited), "T1_T2": s06("new_name", base), "T2_T1": s06("new_name", base), "Tstar": s06("new_name", edited)}
    elif stratum == 7:
        caller = derive(seed, "caller-input", 4, 17)
        states = {"P0": s07(1, 0, base), "T1": s07(2, 0, base), "T2": s07(1, caller, base), "T1_T2": s07(1, caller, base), "T2_T1": s07(2, 0, base), "Tstar": s07(2, caller, base)}
    else:
        contract = derive(seed, "precondition", 1, 3)
        states = {"P0": s08("pure", 0, 3, base), "T1": s08("io", 0, 3, base), "T2": s08("pure", contract, contract, base), "T1_T2": s08("pure", contract, contract, base), "T2_T1": s08("io", 0, 3, base), "Tstar": s08("io", contract, contract, base)}
    states["reference"] = states["Tstar"]
    return states, {"writer_1_parameter": d1, "writer_2_parameter": d2}


def build(output: Path, stratum: int, index: int, implementation_freeze_sha256: str | None, control: bool) -> dict:
    if control:
        study_seed = None
        candidate_seed = sha(f"PERMANENTLY-EXCLUDED-SS3-R1-CONTROL\n{stratum}")
        candidate_id = f"SS3-V2R1-CONTROL-S{stratum:02d}"
    else:
        if not implementation_freeze_sha256:
            raise ValueError("implementation freeze SHA required")
        study_seed, candidate_seed = seeds(stratum, index, implementation_freeze_sha256)
        candidate_id = f"SS3-V2R1-S{stratum:02d}-C{index:03d}"
    states, public_parameters = states_for(stratum, candidate_seed)
    for label, modules in states.items():
        write_project(output / label, modules)
    transform = {
        "schema_version": "alva-v2-ss3-r1-transform-v1",
        "candidate_id": candidate_id,
        "study": "SS3-V2",
        "population_revision": "R1",
        "stratum": stratum,
        "index": index,
        "family": FAMILIES[stratum],
        "classification": "COMMUTES" if stratum <= 4 else "CONFLICTS",
        "candidate_seed_sha256": None if control else candidate_seed,
        "study_seed_sha256": study_seed,
        "control_permanently_excluded": control,
        "construction_parameters": public_parameters,
        "states": ["P0", "T1", "T2", "T1_T2", "T2_T1", "Tstar", "reference"],
    }
    (output / "TRANSFORMATION.json").write_bytes((json.dumps(transform, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return transform


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--stratum", type=int, choices=range(1, 9), required=True)
    parser.add_argument("--index", type=int, default=0)
    parser.add_argument("--implementation-freeze-sha256")
    parser.add_argument("--control", action="store_true")
    args = parser.parse_args()
    build(args.output, args.stratum, args.index, args.implementation_freeze_sha256, args.control)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
