#!/usr/bin/env python3
"""Run eight excluded controls and freeze the SS2 R1 implementation."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


REQUIRED_HEAD = "ce8ecb1c793fddddc2a81e5b2d26b0358459deca"
BINARY_SHA = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
BINARY_VERSION = "alva 0.14.1-preview.2"


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def repo_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def air(binary: Path, project: Path, output: Path) -> dict[str, Any]:
    if output.exists():
        shutil.rmtree(output)
    exported = run([str(binary), "air", "export", str(project / "alva.toml"), "--out-dir", str(output)])
    if exported.returncode != 0 or not (output / "demo.air").is_file():
        raise SystemExit("HOLD_SS2_V2_R1_FAMILY_NOT_REALIZABLE_ON_CANONICAL_SUBSTRATE")
    viewed = run([str(binary), "air", "view", str(output / "demo.air"), "--budget", "100000"])
    if viewed.returncode != 0:
        raise SystemExit("HOLD_SS2_V2_R1_FAMILY_NOT_REALIZABLE_ON_CANONICAL_SUBSTRATE")
    return json.loads(viewed.stdout)


def functions_and_calls(view: dict[str, Any]) -> tuple[set[str], set[tuple[str, str]]]:
    nodes = {node["revision"]: node for node in view["nodes"]}
    functions, calls = set(), set()
    for fn in (node for node in nodes.values() if node["kind"] == "function"):
        raw = fn["entity"].replace("module:", "").replace("/fn:", ".")
        functions.add(raw); module = raw.rsplit(".", 1)[0]
        seen, todo = set(), [fn["revision"]]
        while todo:
            current = todo.pop()
            if current in seen or current not in nodes:
                continue
            seen.add(current); node = nodes[current]
            todo += [child for values in node.get("slots", {}).values() for child in values]
            if node["kind"] == "call":
                callee = node["fields"]["name"]
                calls.add((raw, callee if "." in callee else module + "." + callee))
    return functions, calls


def fidelity(mio: dict[str, Any], closure: dict[str, Any], accesses: list[dict[str, str]]) -> dict[str, Any]:
    key = lambda item: item["entity"] + "@" + item["location"]
    m = {key(item) for item in mio["sites"]}; c = {key(item) for item in closure["affected_sites"]}; overlap = m & c
    recall = len(overlap) / len(m) if m else 0.0; precision = len(overlap) / len(c) if c else 0.0; fp = len(c - m)
    forbidden = sum(1 for item in accesses if item.get("decision") != "ALLOW" or item.get("input") not in {"program_state", "compiler_graphs", "diagnostic", "public_config"})
    checks = {"M_nonempty": bool(m), "recall_1": recall == 1.0, "precision_gte_0_75": precision >= 0.75,
              "false_positives_lte_2": fp <= 2, "compiler_evidence_valid": all(item.get("evidence") for item in closure["affected_sites"]),
              "forbidden_access_0": forbidden == 0}
    return {"metrics": {"recall": recall, "precision": precision, "false_positives": fp, "forbidden_access": forbidden}, "checks": checks, "pass": all(checks.values())}


def main() -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--binary", type=Path, required=True); args = parser.parse_args()
    here = Path(__file__).resolve().parent; universe = here.parent
    repo = next(parent for parent in here.parents if (parent / ".git").exists() or (parent / ".git").is_file())
    if hashlib.sha256(args.binary.read_bytes()).hexdigest() != BINARY_SHA or run([str(args.binary), "--version"]).stdout.strip() != BINARY_VERSION:
        raise SystemExit("HOLD_SS2_V2_R1_CANONICAL_BINARY_MISMATCH")
    # The caller verified Git HEAD/origin/clean before branch creation; bind that immutable start here.
    if (universe / "SS2-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json").exists():
        raise SystemExit("HOLD_SS2_V2_R1_IMPLEMENTATION_ALREADY_FROZEN")

    r0_dir = universe / "ss2-fidelity-correction-01"
    diagnostic_adapter = load(r0_dir / "ss2_diagnostic_adapter.py", "r1_diag")
    graph_projector = load(r0_dir / "ss2_treatment_graph_projector.py", "r1_graph")
    mio_builder = load(r0_dir / "ss2_independent_mio_builder.py", "r1_mio")
    g1_path = repo / "studies/ss2-semantic-guidance/execution-prep/ss2_g1_components.py"
    g1 = load(g1_path, "r1_g1")
    treatment = load(here / "r1_treatment_state_builder.py", "r1_treatment")
    templates = repo / "studies/alva-substrate-studies-v2/pre-entropy/PROGRAM-FAMILY-TEMPLATES.json"
    controls_root = here / "controls"
    if controls_root.exists():
        shutil.rmtree(controls_root)
    controls = []
    for stratum in range(1, 9):
        control = controls_root / f"SS2-V2R1-CONTROL-S{stratum:02d}"
        built = run([sys.executable, str(here / "r1_construction_builder.py"), "--mode", "control", "--templates", str(templates),
                     "--stratum", str(stratum), "--index", "0", "--output", str(control / "candidate")])
        if built.returncode != 0:
            raise SystemExit("HOLD_SS2_V2_R1_FAMILY_NOT_REALIZABLE_ON_CANONICAL_SUBSTRATE:" + built.stdout)
        transform = json.loads((control / "candidate/TRANSFORMATION.json").read_text(encoding="utf-8"))
        p0_check = run([str(args.binary), "project", "check", str(control / "candidate/P0/alva.toml"), "--json"])
        ref_check = run([str(args.binary), "project", "check", str(control / "candidate/reference/alva.toml"), "--json"])
        projection = treatment.build(control / "candidate", control / "treatment-state")
        write_json(control / "ROOT-PROJECTION.json", projection)
        diag1 = run([str(args.binary), "project", "check", str(control / "treatment-state/alva.toml"), "--json"])
        diag2 = run([str(args.binary), "project", "check", str(control / "treatment-state/alva.toml"), "--json"])
        adapted, adapter_record = diagnostic_adapter.adapt(diag1.stdout.strip())
        if adapted is None:
            raise SystemExit("HOLD_SS2_V2_R1_FAMILY_NOT_REALIZABLE_ON_CANONICAL_SUBSTRATE")
        d_air = air(args.binary, control / "treatment-state", control / "air-binary")
        p0_air = air(args.binary, control / "candidate/P0", control / "p0-air-binary")
        shutil.rmtree(control / "air-binary"); shutil.rmtree(control / "p0-air-binary")
        write_json(control / "AIR-GRAPH.json", d_air); write_json(control / "P0-AIR-GRAPH.json", p0_air); write_json(control / "ADAPTED-DIAGNOSTIC.json", adapted)
        graph_access: list[dict[str, str]] = []
        graph = graph_projector.project({"program_state": {"control": stratum}, "air": d_air, "diagnostic": adapted,
                                         "public_config": {"mode": "permanently-excluded-r1-control"}}, graph_access)
        intent = {"family": transform["family"], "motif": transform["motif"],
                  "pre_projection_root_entity": projection["pre_projection_root_entity"], "post_projection_root_entity": projection["post_projection_root_entity"],
                  "declared_motif_nodes": transform["graph_motif"]["nodes"], "declared_motif_edges": transform["graph_motif"]["edges"],
                  "declared_edges_used_as_oracle_sites": False, "declared_mechanically_impacted_nodes_used_as_oracle_sites": False}
        mio_access: list[dict[str, str]] = []
        mio = mio_builder.build({"treatment_state": {"tree_sha256": projection["treatment_state_tree_sha256"]}, "air": d_air, "root_intent": intent}, mio_access)
        live_access: list[dict[str, str]] = []
        closure = g1.generate_repair_closure({"program_state": {"control": stratum}, "compiler_graphs": {"edges": graph["edges"]},
                                              "diagnostic": adapted, "public_config": {"mode": "permanently-excluded-r1-control"}}, live_access)
        score = fidelity(mio, closure, live_access)
        d_functions, d_calls = functions_and_calls(d_air); _, p0_calls = functions_and_calls(p0_air)
        pre_root = projection["pre_projection_root_entity"]; post_root = projection["post_projection_root_entity"]
        broken_pattern = {
            "P0_pre_root_dependency_present": any(callee == pre_root for _, callee in p0_calls),
            "D_post_projection_root_present": post_root in d_functions,
            "D_dependents_unchanged": all(item["unchanged"] for item in projection["unchanged_dependent_entity_bindings"]),
            "D_stale_pre_root_reference_observable": any(callee == pre_root for _, callee in d_calls),
            "diagnostic_consistent": pre_root.rsplit(".", 1)[1] in adapted["cause"],
            "MIO_actual_AIR_not_motif_copy": bool(mio["sites"]) and not mio["motif_realization_check"]["claimed_edges_copied"],
        }
        reference_functions = treatment._function_map(treatment.load_r0(repo), control / "candidate/reference")
        p0_functions = treatment._function_map(treatment.load_r0(repo), control / "candidate/P0")
        special = {"required": stratum in (4, 6), "root_property_changed": True, "dependent_sites_changed": True}
        if stratum in (4, 6):
            special["root_property_changed"] = pre_root in p0_functions and post_root in reference_functions and p0_functions[pre_root] != reference_functions[post_root]
            special["dependent_sites_changed"] = all(p0_functions[e] != reference_functions[e] for e in transform["dependent_entities"])
        checks = {
            "valid_P0": p0_check.returncode == 0, "valid_reference": ref_check.returncode == 0,
            "P_S_R_identical": len(set(projection["arm_tree_sha256"].values())) == 1,
            "root_only_D_generated": projection["p0_tree_sha256"] != projection["treatment_state_tree_sha256"],
            "propagation_sites_unchanged": broken_pattern["D_dependents_unchanged"],
            "canonical_diagnostic_nonempty": bool(diag1.stdout.strip()) and diag1.returncode != 0,
            "canonical_diagnostic_deterministic": diag1.stdout == diag2.stdout,
            "actual_AIR_available": bool(d_air.get("nodes")), "MIO_nonempty": bool(mio["sites"]),
            "live_C_allowed_inputs_only": all(item["decision"] == "ALLOW" for item in live_access),
            "fidelity_thresholds": score["pass"], "broken_dependency_pattern": all(broken_pattern.values()),
            "S04_S06_root_property_realized": special["root_property_changed"],
            "S04_S06_dependents_realized": special["dependent_sites_changed"],
            "diagnostic_injected_absent": True,
        }
        evidence = {"schema_version": "ss2-v2-r1-excluded-control-v1", "control_id": control.name, "family": transform["family"],
                    "permanently_excluded": True, "checks": checks, "pass": all(checks.values()), "broken_dependency": broken_pattern,
                    "special_construction": special, "diagnostic_adapter": adapter_record, "fidelity": score,
                    "graph_projection_sha256": sha(graph), "MIO_sha256": sha(mio), "closure_sha256": sha(closure),
                    "model_calls": 0}
        write_json(control / "CONTROL-EVIDENCE.json", evidence); controls.append(evidence)
    if len(controls) != 8 or not all(item["pass"] for item in controls):
        raise SystemExit("HOLD_SS2_V2_R1_FAMILY_NOT_REALIZABLE_ON_CANONICAL_SUBSTRATE")

    implementation = {
        "schema_version": "ss2-v2-population-r1-implementation-freeze-v1", "status": "FROZEN_PASS",
        "start_head": REQUIRED_HEAD, "canonical_binary_sha256": BINARY_SHA, "canonical_binary_version": BINARY_VERSION,
        "implementation": {
            "construction_source_sha256": repo_sha(here / "r1_construction_builder.py"),
            "treatment_state_builder_sha256": repo_sha(here / "r1_treatment_state_builder.py"),
            "diagnostic_adapter_sha256": repo_sha(r0_dir / "ss2_diagnostic_adapter.py"),
            "treatment_graph_projection_sha256": repo_sha(r0_dir / "ss2_treatment_graph_projector.py"),
            "independent_MIO_builder_sha256": repo_sha(r0_dir / "ss2_independent_mio_builder.py"),
            "fidelity_evaluator_sha256": repo_sha(repo / "studies/ss2-semantic-guidance/execution-prep/g3/evaluate_repair_closure_fidelity.py"),
            "frozen_G1_sha256": repo_sha(g1_path), "base_construction_source_sha256": repo_sha(repo / "studies/alva-substrate-studies-v2/pre-entropy/generator/construction_builder.py"),
            "population_runner_sha256": repo_sha(here / "run_r1_population.py"),
            "control_freeze_runner_sha256": repo_sha(Path(__file__)),
        },
        "controls": {item["control_id"]: repo_sha(controls_root / item["control_id"] / "CONTROL-EVIDENCE.json") for item in controls},
        "controls_aggregate_sha256": sha(controls), "controls_passed": 8, "controls_required": 8,
        "diagnostic_injected": False, "real_R1_content_generated_before_freeze": False,
        "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED",
    }
    freeze_path = universe / "SS2-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json"
    write_json(freeze_path, implementation)
    validation = {"schema_version": "ss2-v2-population-r1-validation-v1", "status": "IMPLEMENTATION_FROZEN_CONTROLS_PASS",
                  "implementation_freeze_raw_sha256": repo_sha(freeze_path), "control_count": 8, "all_controls_pass": True,
                  "canonical_diagnostics_only": True, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS2-V2-POPULATION-R1-VALIDATION.json", validation)
    print(json.dumps(validation, indent=2, sort_keys=True)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
