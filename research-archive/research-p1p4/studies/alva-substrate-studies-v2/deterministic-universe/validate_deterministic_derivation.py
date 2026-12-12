#!/usr/bin/env python3
"""Zero-model validation for Deterministic Universe Derivation Amendment 04."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path


START_COMMIT = "6682196db8d8ae5bbadaf99b77714876420b77f8"
DOMAIN = "ALVA-V2-DETERMINISTIC-UNIVERSE-V1"
R2 = "9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa"
FREEZE04 = "b7a0ba622ffb608c06a41cf86c7887ad315a63a435bce63b12c3f155cadd84a7"
COMMON = "f3a76f61a6b24b3ef510deca30808d63c7dbe27112a5bce32b55d718834a16c2"
BUILDER_REL = "studies/alva-substrate-studies-v2/pre-entropy/generator/construction_builder.py"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def expected(study: str, stratum: int, index: int) -> tuple[str, str, str, str]:
    study_material = DOMAIN + "\n" + R2 + "\n" + FREEZE04 + "\n" + COMMON + "\n" + study
    study_seed = sha256_bytes(study_material.encode("utf-8"))
    candidate_material = study_seed + "\n" + str(stratum) + "\n" + f"{index:06d}"
    candidate_seed = sha256_bytes(candidate_material.encode("utf-8"))
    return study_material, study_seed, candidate_material, candidate_seed


def load_builder(path: Path):
    spec = importlib.util.spec_from_file_location("deterministic_construction_builder", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("builder import failed")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def tree_hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256_file(path)
        for path in sorted(item for item in root.rglob("*") if item.is_file())
    }


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = args.repo.resolve()
    builder_path = repo / BUILDER_REL
    templates = repo / "studies/alva-substrate-studies-v2/pre-entropy/PROGRAM-FAMILY-TEMPLATES.json"
    builder = load_builder(builder_path)

    frozen_paths = {
        "R2": repo / "studies/alva-substrate-studies-v2/SUBSTRATE-STUDIES-V2-DESIGN-PACKAGE-MANIFEST-R2.json",
        "FREEZE04": repo / "studies/alva-substrate-studies-v2/pre-entropy/PRE-ENTROPY-IMPLEMENTATION-FREEZE-04.json",
        "COMMON": repo / "studies/alva-substrate-studies-v2/common-substrate/COMMON-SUBSTRATE-QUALIFICATION-AMENDMENT-01-FREEZE.json",
    }
    observed_hashes = {name: sha256_file(path) for name, path in frozen_paths.items()}

    vectors = []
    for study, stratum, index in (
        ("SS1-V2", 1, 0),
        ("SS2-V2", 6, 73),
        ("SS3-V2", 8, 127),
    ):
        study_material, expected_study, candidate_material, expected_candidate = expected(study, stratum, index)
        observed_study, observed_candidate = builder.candidate_seed(study, stratum, index)
        vectors.append(
            {
                "study": study,
                "stratum": stratum,
                "index": index,
                "study_seed_material_utf8": study_material,
                "expected_study_seed": expected_study,
                "observed_study_seed": observed_study,
                "candidate_seed_material_utf8": candidate_material,
                "expected_candidate_seed": expected_candidate,
                "observed_candidate_seed": observed_candidate,
                "exact_match": expected_study == observed_study and expected_candidate == observed_candidate,
            }
        )

    _, ss1_seed, _, base_candidate = expected("SS1-V2", 1, 0)
    _, ss2_seed, _, _ = expected("SS2-V2", 1, 0)
    _, _, _, changed_stratum = expected("SS1-V2", 2, 0)
    _, _, _, changed_index = expected("SS1-V2", 1, 1)

    source = builder_path.read_text(encoding="utf-8")
    forbidden_dependency_tokens = (
        "import random",
        "from random",
        "import time",
        "from time",
        "datetime.now",
        "utcnow",
        "urllib",
        "requests",
        "httpx",
        "socket",
        "secrets",
        "os.urandom",
    )

    with tempfile.TemporaryDirectory(prefix="alva-v2-deterministic-validation-") as tmp_text:
        tmp = Path(tmp_text)
        old_builder = tmp / "old_construction_builder.py"
        old = run(["git", "show", f"{START_COMMIT}:{BUILDER_REL}"])
        if old.returncode != 0:
            raise SystemExit("HOLD_DETERMINISTIC_VALIDATION_START_BUILDER_UNAVAILABLE")
        old_builder.write_text(old.stdout, encoding="utf-8", newline="\n")

        family_identity = []
        for study in ("SS1-V2", "SS2-V2", "SS3-V2"):
            for stratum in range(1, 9):
                old_out = tmp / "old" / study / str(stratum)
                new_out = tmp / "new" / study / str(stratum)
                common = [
                    "--mode", "toy",
                    "--toy-seed", f"PERMANENTLY-EXCLUDED-TOY-{study}-{stratum}",
                    "--templates", str(templates),
                    "--study", study,
                    "--stratum", str(stratum),
                    "--index", "0",
                ]
                old_run = run([sys.executable, str(old_builder), *common, "--output", str(old_out)])
                new_run = run([sys.executable, str(builder_path), *common, "--output", str(new_out)])
                old_hashes = tree_hashes(old_out) if old_run.returncode == 0 else {}
                new_hashes = tree_hashes(new_out) if new_run.returncode == 0 else {}
                family_identity.append(
                    {
                        "study": study,
                        "stratum": stratum,
                        "old_returncode": old_run.returncode,
                        "new_returncode": new_run.returncode,
                        "file_count": len(new_hashes),
                        "byte_identical": old_hashes == new_hashes and bool(new_hashes),
                    }
                )

        injection_results = []
        base = [
            sys.executable,
            str(builder_path),
            "--mode", "candidate",
            "--templates", str(templates),
            "--study", "SS1-V2",
            "--stratum", "1",
            "--index", "0",
        ]
        for flag, value in (
            ("--seed", "researcher-choice"),
            ("--entropy-receipt", "forbidden.json"),
            ("--timestamp", "1788667200000"),
        ):
            output = tmp / (flag.removeprefix("--") + "-must-not-exist")
            result = run([*base, flag, value, "--output", str(output)])
            injection_results.append(
                {"flag": flag, "returncode": result.returncode, "output_created": output.exists(), "rejected": result.returncode != 0 and not output.exists()}
            )

    checks = {
        "exact_r2_binding": observed_hashes["R2"] == R2 == builder.R2_SHA256,
        "exact_pre_entropy_freeze04_binding": observed_hashes["FREEZE04"] == FREEZE04 == builder.PRE_ENTROPY_FREEZE04_SHA256,
        "exact_operative_common_substrate_binding": observed_hashes["COMMON"] == COMMON == builder.COMMON_SUBSTRATE_FREEZE_SHA256,
        "common_substrate_is_frozen_pass": json.loads(frozen_paths["COMMON"].read_text(encoding="utf-8"))["status"] == "FROZEN_PASS",
        "all_three_derivation_vectors_match": all(row["exact_match"] for row in vectors),
        "changing_study_changes_study_seed": ss1_seed != ss2_seed,
        "changing_stratum_changes_candidate_seed": base_candidate != changed_stratum,
        "changing_index_changes_candidate_seed": base_candidate != changed_index,
        "researcher_seed_entropy_and_timestamp_injection_rejected": all(row["rejected"] for row in injection_results),
        "no_time_network_or_randomness_dependency": not any(token in source for token in forbidden_dependency_tokens),
        "all_24_toy_family_outputs_byte_identical_to_start_commit": len(family_identity) == 24 and all(row["byte_identical"] for row in family_identity),
        "prior_family_qualification_frozen_pass": json.loads((repo / "studies/alva-substrate-studies-v2/pre-entropy/GENERATOR-IMPLEMENTATION-QUALIFICATION-RUN-10.json").read_text(encoding="utf-8"))["status"] == "PASS",
        "candidate_content_zero": not (repo / "studies/alva-substrate-studies-v2/deterministic-universe/candidates").exists(),
        "model_calls_zero": True,
        "pilot_and_formal_not_authorized": True,
    }
    report = {
        "schema_version": "alva-v2-deterministic-universe-derivation-validation-v1",
        "status": "FROZEN_PASS_READY_FOR_NARROW_REVIEW" if all(checks.values()) else "HOLD_DETERMINISTIC_UNIVERSE_DERIVATION_VALIDATION",
        "start_commit": START_COMMIT,
        "checks": checks,
        "failure_count": sum(not value for value in checks.values()),
        "frozen_input_observed_sha256": observed_hashes,
        "derivation_vectors": vectors,
        "separation_vectors": {
            "SS1_study_seed": ss1_seed,
            "SS2_study_seed": ss2_seed,
            "SS1_S1_I000000_candidate_seed": base_candidate,
            "SS1_S2_I000000_candidate_seed": changed_stratum,
            "SS1_S1_I000001_candidate_seed": changed_index,
        },
        "injection_results": injection_results,
        "toy_family_byte_identity": family_identity,
        "real_candidate_content": 0,
        "model_calls": 0,
        "candidate_generation": "NOT_AUTHORIZED_PENDING_NARROW_REVIEW",
        "pilot": "NOT_AUTHORIZED",
        "formal": "NOT_AUTHORIZED",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0 if all(checks.values()) else 2


if __name__ == "__main__":
    raise SystemExit(main())
