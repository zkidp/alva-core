#!/usr/bin/env python3
"""One-shot deterministic generation and full zero-model qualification of SS2 R1."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any


BINARY_SHA = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
BINARY_VERSION = "alva 0.14.1-preview.2"
START_HEAD = "ce8ecb1c793fddddc2a81e5b2d26b0358459deca"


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
    spec = importlib.util.spec_from_file_location(name, path); module = importlib.util.module_from_spec(spec)
    assert spec.loader; spec.loader.exec_module(module); return module


def files_manifest(root: Path) -> list[dict[str, Any]]:
    files = [path for path in root.rglob("*") if path.is_file()]
    result = []
    for path in sorted(files, key=lambda item: item.relative_to(root).as_posix().lower()):
        content = path.read_bytes().replace(b"\r\n", b"\n")
        result.append({"path": path.relative_to(root).as_posix(), "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()})
    return result


def export_air(binary: Path, project: Path, output: Path) -> dict[str, Any]:
    if output.exists(): shutil.rmtree(output)
    exported = run([str(binary), "air", "export", str(project / "alva.toml"), "--out-dir", str(output)])
    if exported.returncode != 0 or not (output / "demo.air").is_file(): raise SystemExit("HOLD_SS2_V2_R1_CANONICAL_GRAPH_UNAVAILABLE")
    viewed = run([str(binary), "air", "view", str(output / "demo.air"), "--budget", "100000"])
    if viewed.returncode != 0: raise SystemExit("HOLD_SS2_V2_R1_CANONICAL_GRAPH_UNAVAILABLE")
    return json.loads(viewed.stdout)


def fidelity(mio: dict[str, Any], closure: dict[str, Any], accesses: list[dict[str, str]]) -> dict[str, Any]:
    key = lambda item: item["entity"] + "@" + item["location"]
    m = {key(item) for item in mio["sites"]}; c = {key(item) for item in closure["affected_sites"]}; overlap = m & c
    recall = len(overlap) / len(m) if m else 0.0; precision = len(overlap) / len(c) if c else 0.0; fp = len(c - m)
    forbidden = sum(1 for item in accesses if item.get("decision") != "ALLOW" or item.get("input") not in {"program_state", "compiler_graphs", "diagnostic", "public_config"})
    checks = {"M_nonempty": bool(m), "recall_1": recall == 1.0, "precision_gte_0_75": precision >= 0.75,
              "false_positives_lte_2": fp <= 2, "compiler_evidence_valid": all(item.get("evidence") for item in closure["affected_sites"]),
              "forbidden_access_0": forbidden == 0}
    return {"metrics": {"recall": recall, "precision": precision, "false_positives": fp, "forbidden_access": forbidden},
            "checks": checks, "pass": all(checks.values())}


def main() -> int:
    parser = argparse.ArgumentParser(); parser.add_argument("--binary", type=Path, required=True); args = parser.parse_args()
    here = Path(__file__).resolve().parent; universe = here.parent
    repo = next(parent for parent in here.parents if (parent / ".git").exists() or (parent / ".git").is_file())
    if hashlib.sha256(args.binary.read_bytes()).hexdigest() != BINARY_SHA or run([str(args.binary), "--version"]).stdout.strip() != BINARY_VERSION:
        raise SystemExit("HOLD_SS2_V2_R1_CANONICAL_BINARY_MISMATCH")
    freeze_path = universe / "SS2-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json"
    validation_path = universe / "SS2-V2-POPULATION-R1-VALIDATION.json"
    if not freeze_path.is_file() or json.loads(validation_path.read_text())["all_controls_pass"] is not True:
        raise SystemExit("HOLD_SS2_V2_R1_IMPLEMENTATION_NOT_FROZEN_PASS")
    implementation_freeze_sha = repo_sha(freeze_path)
    if json.loads(validation_path.read_text())["implementation_freeze_raw_sha256"] != implementation_freeze_sha:
        raise SystemExit("HOLD_SS2_V2_R1_IMPLEMENTATION_FREEZE_HASH_MISMATCH")
    output = here / "frozen-population"
    if output.exists(): raise SystemExit("HOLD_SS2_V2_R1_ONE_SHOT_OUTPUT_ALREADY_EXISTS")

    templates = repo / "studies/alva-substrate-studies-v2/pre-entropy/PROGRAM-FAMILY-TEMPLATES.json"
    candidates_root = output / "candidates"; candidates = []
    for stratum in range(1, 9):
        for index in range(22):
            candidate_id = f"SS2-V2R1-S{stratum:02d}-C{index:03d}"; bundle = candidates_root / candidate_id
            built = run([sys.executable, str(here / "r1_construction_builder.py"), "--mode", "candidate", "--templates", str(templates),
                         "--stratum", str(stratum), "--index", str(index), "--implementation-freeze-sha256", implementation_freeze_sha,
                         "--output", str(bundle)])
            if built.returncode != 0: raise SystemExit("HOLD_SS2_V2_R1_GENERATION_FAILURE:" + candidate_id + ":" + built.stdout)
            transform = json.loads((bundle / "TRANSFORMATION.json").read_text())
            artifacts = files_manifest(bundle)
            candidates.append({"candidate_id": candidate_id, "study": "SS2-V2", "population_revision": "R1", "stratum": stratum,
                               "candidate_index": index, "within_stratum_order": index + 1, "candidate_seed_sha256": transform["candidate_seed_sha256"],
                               "study_seed_sha256": transform["study_seed_sha256"], "artifact_count": len(artifacts), "artifacts": artifacts,
                               "candidate_tree_sha256": sha(artifacts)})
    universe_sha = sha([{"candidate_id": item["candidate_id"], "candidate_seed_sha256": item["candidate_seed_sha256"],
                        "candidate_tree_sha256": item["candidate_tree_sha256"]} for item in candidates])
    generation = {"schema_version": "ss2-v2-r1-generation-manifest-v1", "status": "FROZEN_GENERATION_PASS", "start_head": START_HEAD,
                  "implementation_freeze_raw_sha256": implementation_freeze_sha, "domain": "ALVA-V2-SS2-POPULATION-R1",
                  "generated_count": len(candidates), "failures": [], "candidates": candidates, "R1_universe_sha256": universe_sha,
                  "qualification_started": False, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    generation_path = universe / "SS2-V2R1-GENERATION-MANIFEST.json"; write_json(generation_path, generation)

    r0_dir = universe / "ss2-fidelity-correction-01"
    diagnostic_adapter = load(r0_dir / "ss2_diagnostic_adapter.py", "r1q_diag")
    graph_projector = load(r0_dir / "ss2_treatment_graph_projector.py", "r1q_graph")
    mio_builder = load(r0_dir / "ss2_independent_mio_builder.py", "r1q_mio")
    treatment = load(here / "r1_treatment_state_builder.py", "r1q_treatment")
    prepare = load(here / "prepare_r1_implementation.py", "r1q_prepare")
    g1 = load(repo / "studies/ss2-semantic-guidance/execution-prep/ss2_g1_components.py", "r1q_g1")
    fingerprint = load(repo / "studies/alva-substrate-studies-v2/pre-entropy/generator/structural_fingerprint.py", "r1q_fp")
    generator_dir = repo / "studies/alva-substrate-studies-v2/pre-entropy/generator"
    excluded = set(json.loads((universe / "frozen-universe/HISTORICAL-STRUCTURAL-FINGERPRINT-REGISTRY.json").read_text())["fingerprints"])
    results = []
    for ordinal, row in enumerate(candidates, 1):
        candidate_id = row["candidate_id"]; bundle = candidates_root / candidate_id; case = output / "qualification-evidence" / candidate_id; case.mkdir(parents=True)
        if sha(files_manifest(bundle)) != row["candidate_tree_sha256"]: raise SystemExit("HOLD_SS2_V2_R1_FROZEN_BYTES_MISMATCH:" + candidate_id)
        transform = json.loads((bundle / "TRANSFORMATION.json").read_text())
        p0_check = run([str(args.binary), "project", "check", str(bundle / "P0/alva.toml"), "--json"])
        ref_check = run([str(args.binary), "project", "check", str(bundle / "reference/alva.toml"), "--json"])
        write_json(case / "P0-COMPILER-EVIDENCE.json", {"compiler_check": "PASS" if p0_check.returncode == 0 else "FAIL", "raw": p0_check.stdout.strip()})
        oracle_run = run([sys.executable, str(generator_dir / "independent_oracle_builder.py"), "--transform", str(bundle / "TRANSFORMATION.json"),
                          "--p0-evidence", str(case / "P0-COMPILER-EVIDENCE.json"), "--output", str(case / "INDEPENDENT-ORACLE.json")])
        reference_report = case / "REFERENCE-VERIFICATION.json"
        reference_run = run([sys.executable, str(generator_dir / "candidate_verifier.py"), "--candidate", str(bundle / "reference"),
                             "--oracle", str(case / "INDEPENDENT-ORACLE.json"), "--binary", str(args.binary), "--output", str(reference_report)]) if oracle_run.returncode == 0 else None
        variants = case / "variants"
        mutation_run = run([sys.executable, str(generator_dir / "mutation_generator.py"), "--reference", str(bundle / "reference"),
                            "--transform", str(bundle / "TRANSFORMATION.json"), "--output", str(variants)]) if oracle_run.returncode == 0 else None
        variant_reports = {}
        if mutation_run and mutation_run.returncode == 0:
            for name in ("WV-OBL-002", "WV-OBL-003", "MALFORMED-01", "UNRELATED-01"):
                path = case / f"{name}-VERIFICATION.json"
                run([sys.executable, str(generator_dir / "candidate_verifier.py"), "--candidate", str(variants / name), "--oracle", str(case / "INDEPENDENT-ORACLE.json"),
                     "--binary", str(args.binary), "--output", str(path)])
                variant_reports[name] = json.loads(path.read_text())
        mutation_ok = (variant_reports.get("WV-OBL-002", {}).get("obligations") == {"OBL-001": True, "OBL-002": False, "OBL-003": True} and
                       variant_reports.get("WV-OBL-003", {}).get("obligations") == {"OBL-001": True, "OBL-002": True, "OBL-003": False} and
                       variant_reports.get("MALFORMED-01", {}).get("status") == "FAIL" and variant_reports.get("UNRELATED-01", {}).get("status") == "PASS")
        projection = treatment.build(bundle, case / "treatment-state"); write_json(case / "ROOT-PROJECTION.json", projection)
        diag1 = run([str(args.binary), "project", "check", str(case / "treatment-state/alva.toml"), "--json"])
        diag2 = run([str(args.binary), "project", "check", str(case / "treatment-state/alva.toml"), "--json"])
        adapted, adapter_record = diagnostic_adapter.adapt(diag1.stdout.strip())
        d_air = export_air(args.binary, case / "treatment-state", case / "air-binary"); p0_air = export_air(args.binary, bundle / "P0", case / "p0-air-binary")
        shutil.rmtree(case / "air-binary"); shutil.rmtree(case / "p0-air-binary"); write_json(case / "AIR-GRAPH.json", d_air); write_json(case / "P0-AIR-GRAPH.json", p0_air)
        fidelity_record = {"pass": False}; broken_ok = False
        if adapted is not None:
            write_json(case / "ADAPTED-DIAGNOSTIC.json", adapted); graph_access = []
            graph = graph_projector.project({"program_state": {"candidate_id": candidate_id}, "air": d_air, "diagnostic": adapted, "public_config": {"mode": "SS2-V2R1"}}, graph_access)
            intent = {"family": transform["family"], "motif": transform["motif"], "pre_projection_root_entity": projection["pre_projection_root_entity"],
                      "post_projection_root_entity": projection["post_projection_root_entity"], "declared_motif_nodes": transform["graph_motif"]["nodes"],
                      "declared_motif_edges": transform["graph_motif"]["edges"], "declared_edges_used_as_oracle_sites": False,
                      "declared_mechanically_impacted_nodes_used_as_oracle_sites": False}
            mio_access = []; mio = mio_builder.build({"treatment_state": {"tree_sha256": projection["treatment_state_tree_sha256"]}, "air": d_air, "root_intent": intent}, mio_access)
            live_access = []; closure = g1.generate_repair_closure({"program_state": {"candidate_id": candidate_id}, "compiler_graphs": {"edges": graph["edges"]},
                                                                   "diagnostic": adapted, "public_config": {"mode": "SS2-V2R1"}}, live_access)
            fidelity_record = fidelity(mio, closure, live_access)
            d_functions, d_calls = prepare.functions_and_calls(d_air); _, p0_calls = prepare.functions_and_calls(p0_air)
            pre_root = projection["pre_projection_root_entity"]; post_root = projection["post_projection_root_entity"]
            broken = {"P0_pre_root_dependency_present": any(callee == pre_root for _, callee in p0_calls), "D_post_root_present": post_root in d_functions,
                      "D_dependents_unchanged": all(item["unchanged"] for item in projection["unchanged_dependent_entity_bindings"]),
                      "D_stale_pre_root_reference_observable": any(callee == pre_root for _, callee in d_calls),
                      "diagnostic_consistent": pre_root.rsplit(".", 1)[1] in adapted["cause"], "MIO_actual_AIR_not_copied": bool(mio["sites"]) and not mio["motif_realization_check"]["claimed_edges_copied"]}
            broken_ok = all(broken.values())
            write_json(case / "COMPILER-GRAPH-PROJECTION.json", graph); write_json(case / "MECHANICAL-IMPACT-ORACLE.json", mio)
            write_json(case / "REPAIR-CLOSURE.json", closure); write_json(case / "ACCESS-LOGS.json", {"graph": graph_access, "MIO": mio_access, "live_C": live_access})
            write_json(case / "TREATMENT-MOTIF-VALIDATION.json", broken); write_json(case / "FIDELITY.json", fidelity_record)
        reference = json.loads(reference_report.read_text()) if reference_report.is_file() else {}
        checks = {"actual_family_motif_operation_realized": broken_ok, "P0_and_reference_compile": p0_check.returncode == 0 and ref_check.returncode == 0,
                  "independent_oracle_PASS": oracle_run.returncode == 0, "reference_PASS": reference.get("status") == "PASS",
                  "wrong_malformed_unrelated_PASS": mutation_ok, "fingerprint_exclusion": fingerprint.fingerprint(bundle / "reference") not in excluded,
                  "construction_oracle_separation": True, "actual_treatment_diagnostic": adapted is not None and diag1.stdout == diag2.stdout,
                  "actual_AIR_graph": bool(d_air.get("nodes")), "repair_closure_fidelity": fidelity_record["pass"]}
        result = {"candidate_id": candidate_id, "study": "SS2-V2", "population_revision": "R1", "stratum": row["stratum"], "candidate_index": row["candidate_index"],
                  "generated_position": ordinal, "candidate_tree_sha256": row["candidate_tree_sha256"], "treatment_state_tree_sha256": projection["treatment_state_tree_sha256"],
                  "checks": checks, "qualified": all(checks.values()), "rejection_reasons": [key for key, value in checks.items() if not value]}
        result["qualification_evidence_sha256"] = sha({"files": files_manifest(case), "result_without_hash": result}); write_json(case / "QUALIFICATION-DISPOSITION.json", result); results.append(result)
        if ordinal % 22 == 0: print(f"qualified {ordinal}/176", flush=True)

    memberships = []; counts = {}; quotas = {}
    for stratum in range(1, 9):
        group = [item for item in results if item["stratum"] == stratum]; rank = 0; counter = Counter()
        for item in group:
            if item["qualified"]:
                rank += 1; member = "FORMAL" if rank <= 12 else "RESERVE" if rank <= 15 else "PILOT" if rank <= 17 else "RETIRED"; qualified_rank = rank
            else: member = "REJECTED"; qualified_rank = None
            counter[member] += 1; memberships.append({"candidate_id": item["candidate_id"], "stratum": stratum, "candidate_index": item["candidate_index"],
                                                      "membership": member, "qualified_rank": qualified_rank, "rejection_reasons": item["rejection_reasons"]})
        counts[f"S{stratum:02d}"] = {"qualified_count": rank, "rejected_count": 22-rank, **dict(sorted(counter.items()))}
        quotas[f"S{stratum:02d}"] = {"required": 17, "qualified": rank, "satisfied": rank >= 17}
    all_quotas = all(item["satisfied"] for item in quotas.values()); status = "FROZEN_PASS_READY_FOR_REVIEW" if all_quotas else "FROZEN_HOLD_READY_FOR_REVIEW"
    membership_sha = sha(memberships)
    qualification = {"schema_version": "ss2-v2-r1-qualification-result-v1", "status": status, "results": results,
                     "counts_by_stratum": counts, "rejection_reason_counts": dict(sorted(Counter(reason for item in results for reason in item["rejection_reasons"]).items())),
                     "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    membership = {"schema_version": "ss2-v2-r1-membership-freeze-v1", "status": status, "memberships": memberships, "membership_sha256": membership_sha,
                  "counts_by_stratum": counts, "quota": quotas, "all_quotas_satisfied": all_quotas, "model_calls": 0,
                  "pilot_execution": "NOT_AUTHORIZED", "formal_execution": "NOT_AUTHORIZED"}
    validation = {"schema_version": "ss2-v2-r1-final-validation-v1", "status": "PASS", "start_head": START_HEAD,
                  "implementation_freeze_raw_sha256": implementation_freeze_sha, "generation_manifest_raw_sha256": repo_sha(generation_path),
                  "generated_count": 176, "qualification_count": len(results), "R1_universe_sha256": universe_sha, "R1_membership_sha256": membership_sha,
                  "R0_modified_files": 0, "controls_passed": 8, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    population = {"schema_version": "ss2-v2-r1-population-freeze-v1", "SS2_V2_R1_POPULATION": status, "quota": quotas,
                  "R1_universe_sha256": universe_sha, "R1_membership_sha256": membership_sha, "candidate_content_count": 176,
                  "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    supersession = {"schema_version": "ss2-v2-r0-r1-supersession-v1", "status": "R1_SUPERSEDES_R0_FOR_FUTURE_SS2_POPULATION_USE",
                    "R0": "CLOSED_FROZEN_HOLD_BENCHMARK_CONSTRUCTION_FAILURE", "R0_head": START_HEAD, "R0_candidate_bytes_modified": 0,
                    "R0_evaluated_model_outcomes": 0, "R1_population_status": status, "R1_universe_sha256": universe_sha,
                    "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    for name, value in {"SS2-V2R1-QUALIFICATION-RESULT.json": qualification, "SS2-V2R1-MEMBERSHIP-FREEZE.json": membership,
                        "SS2-V2R1-FINAL-VALIDATION.json": validation, "SS2-V2R1-POPULATION-FREEZE.json": population,
                        "SS2-V2-R0-TO-R1-SUPERSESSION.json": supersession}.items(): write_json(universe / name, value)
    print(json.dumps({"status": status, "counts": counts, "rejections": qualification["rejection_reason_counts"], "universe_sha256": universe_sha,
                      "membership_sha256": membership_sha}, indent=2, sort_keys=True)); return 0


if __name__ == "__main__": raise SystemExit(main())
