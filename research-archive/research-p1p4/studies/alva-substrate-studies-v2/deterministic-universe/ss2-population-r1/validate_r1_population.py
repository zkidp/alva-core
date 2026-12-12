#!/usr/bin/env python3
"""Independent validation of the frozen SS2 R1 population."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from collections import Counter
from pathlib import Path


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(value: object) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def repo_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def files_manifest(root: Path) -> list[dict]:
    files = [path for path in root.rglob("*") if path.is_file()]
    result = []
    for path in sorted(files, key=lambda item: item.relative_to(root).as_posix().lower()):
        content = path.read_bytes().replace(b"\r\n", b"\n")
        result.append({"path": path.relative_to(root).as_posix(), "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest()})
    return result


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("r1_seed_validator", path); module = importlib.util.module_from_spec(spec)
    assert spec.loader; spec.loader.exec_module(module); return module


def main() -> int:
    here = Path(__file__).resolve().parent; universe = here.parent
    repo = next(parent for parent in here.parents if (parent / ".git").exists() or (parent / ".git").is_file())
    freeze_path = universe / "SS2-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json"
    gen_path = universe / "SS2-V2R1-GENERATION-MANIFEST.json"
    qualification_path = universe / "SS2-V2R1-QUALIFICATION-RESULT.json"
    membership_path = universe / "SS2-V2R1-MEMBERSHIP-FREEZE.json"
    final_validation_path = universe / "SS2-V2R1-FINAL-VALIDATION.json"
    population_path = universe / "SS2-V2R1-POPULATION-FREEZE.json"
    freeze = json.loads(freeze_path.read_text()); generation = json.loads(gen_path.read_text())
    qualification = json.loads(qualification_path.read_text()); membership = json.loads(membership_path.read_text())
    final_validation = json.loads(final_validation_path.read_text()); population = json.loads(population_path.read_text())
    builder = load_module(here / "r1_construction_builder.py")
    freeze_sha = repo_sha(freeze_path); expected_study_seed = builder.study_seed(freeze_sha)
    candidate_rows = generation["candidates"]; result_rows = qualification["results"]; member_rows = membership["memberships"]
    candidate_root = here / "frozen-population/candidates"
    expected_ids = [f"SS2-V2R1-S{s:02d}-C{i:03d}" for s in range(1, 9) for i in range(22)]
    recomputed_universe = sha([{"candidate_id": item["candidate_id"], "candidate_seed_sha256": item["candidate_seed_sha256"],
                               "candidate_tree_sha256": item["candidate_tree_sha256"]} for item in candidate_rows])
    implementation = freeze["implementation"]
    r0_dir = universe / "ss2-fidelity-correction-01"
    implementation_files = {
        "construction_source_sha256": here / "r1_construction_builder.py", "treatment_state_builder_sha256": here / "r1_treatment_state_builder.py",
        "diagnostic_adapter_sha256": r0_dir / "ss2_diagnostic_adapter.py", "treatment_graph_projection_sha256": r0_dir / "ss2_treatment_graph_projector.py",
        "independent_MIO_builder_sha256": r0_dir / "ss2_independent_mio_builder.py",
        "fidelity_evaluator_sha256": repo / "studies/ss2-semantic-guidance/execution-prep/g3/evaluate_repair_closure_fidelity.py",
        "frozen_G1_sha256": repo / "studies/ss2-semantic-guidance/execution-prep/ss2_g1_components.py",
        "base_construction_source_sha256": repo / "studies/alva-substrate-studies-v2/pre-entropy/generator/construction_builder.py",
        "population_runner_sha256": here / "run_r1_population.py", "control_freeze_runner_sha256": here / "prepare_r1_implementation.py",
    }
    checks = {
        "implementation_freeze_hash_bound": generation["implementation_freeze_raw_sha256"] == freeze_sha,
        "implementation_hashes_match": all(implementation[key] == repo_sha(path) for key, path in implementation_files.items()),
        "controls_8_of_8": freeze["controls_passed"] == freeze["controls_required"] == 8 and freeze["diagnostic_injected"] is False,
        "candidate_count_176": len(candidate_rows) == len(result_rows) == len(member_rows) == 176,
        "candidate_ids_exact_order": [item["candidate_id"] for item in candidate_rows] == expected_ids,
        "candidate_tree_hashes_match": all(sha(files_manifest(candidate_root / item["candidate_id"])) == item["candidate_tree_sha256"] for item in candidate_rows),
        "study_seed_exact": all(item["study_seed_sha256"] == expected_study_seed for item in candidate_rows),
        "candidate_seeds_exact_unique": len({item["candidate_seed_sha256"] for item in candidate_rows}) == 176 and all(
            item["candidate_seed_sha256"] == builder.candidate_seed("SS2-V2", "R1", item["stratum"], item["candidate_index"], freeze_sha)[1] for item in candidate_rows),
        "universe_hash_matches": generation["R1_universe_sha256"] == recomputed_universe == population["R1_universe_sha256"],
        "all_qualified": all(item["qualified"] and all(item["checks"].values()) for item in result_rows),
        "no_rejections": qualification["rejection_reason_counts"] == {},
        "all_strata_quota": all(item["satisfied"] and item["qualified"] == 22 for item in membership["quota"].values()),
        "membership_hash_matches": sha(member_rows) == membership["membership_sha256"] == population["R1_membership_sha256"],
        "membership_counts_exact": Counter(item["membership"] for item in member_rows) == Counter({"FORMAL": 96, "RESERVE": 24, "PILOT": 16, "RETIRED": 40}),
        "generation_frozen_before_qualification": generation["qualification_started"] is False and generation["status"] == "FROZEN_GENERATION_PASS",
        "final_status_pass": population["SS2_V2_R1_POPULATION"] == "FROZEN_PASS_READY_FOR_REVIEW" and final_validation["status"] == "PASS",
        "zero_model_unauthorized_execution": all(doc.get("model_calls") == 0 for doc in (freeze, generation, qualification, membership, final_validation, population)),
    }
    r0_paths = [universe / "frozen-universe", universe / "ss2-fidelity-correction-01",
                universe / "SS2-V2-FIDELITY-QUALIFICATION-CORRECTION-01.json", universe / "SS2-V2-FIDELITY-CORRECTION-EXECUTION-HOLD-01.json",
                universe / "SS2-V2-FIDELITY-CORRECTION-RESULT.json", universe / "SS2-V2-FIDELITY-CORRECTION-VALIDATION.json",
                universe / "SS2-V2-MEMBERSHIP-SUPERSESSION-01.json", universe / "SS2-V2-TREATMENT-DELIVERY-STATE-AMENDMENT-01.json",
                universe / "SS2-V2-TREATMENT-STATE-VALIDATION.json", universe / "UNIVERSE-POPULATION-SUPERSESSION-01.json"]
    diff = subprocess.run(["git", "-C", str(repo), "diff", "--exit-code", "ce8ecb1c793fddddc2a81e5b2d26b0358459deca", "--", *map(str, r0_paths)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    checks["R0_modified_files_zero"] = diff.returncode == 0
    summary = {"status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
               "R1_universe_sha256": recomputed_universe, "R1_membership_sha256": membership["membership_sha256"],
               "artifact_sha256": {path.name: repo_sha(path) for path in (freeze_path, gen_path, qualification_path, membership_path, final_validation_path, population_path)}}
    print(json.dumps(summary, indent=2, sort_keys=True)); return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__": raise SystemExit(main())
