#!/usr/bin/env python3
"""Independent structural validation of the frozen SS3 R1 population."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path


START_HEAD = "c932b7f20e0b0010e1f68182bcd4d866ef8b9bf0"
DERIVATION_FREEZE_SHA256 = "7a2d1aca877213dc96cfcf0781c5a88fbcae02cca2dce085026e584a876f284e"


def raw_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def files_manifest(root: Path) -> list[dict]:
    paths = sorted((path for path in root.rglob("*") if path.is_file()), key=lambda path: path.relative_to(root).as_posix())
    return [{"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": raw_sha(path)} for path in paths]


def derive_seeds(implementation_sha: str, stratum: int, index: int) -> tuple[str, str]:
    study_seed = hashlib.sha256((DERIVATION_FREEZE_SHA256 + "\n" + implementation_sha + "\nSS3-V2\nR1").encode()).hexdigest()
    candidate_seed = hashlib.sha256((study_seed + "\n" + str(stratum) + "\n" + f"{index:06d}").encode()).hexdigest()
    return study_seed, candidate_seed


def load_module(path: Path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("validation_oracle", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    args = parser.parse_args()
    repo = args.repo.resolve()
    universe = repo / "studies/alva-substrate-studies-v2/deterministic-universe"
    here = universe / "ss3-population-r1"
    generation = json.loads((universe / "SS3-V2R1-GENERATION-MANIFEST.json").read_text(encoding="utf-8"))
    qualification = json.loads((universe / "SS3-V2R1-QUALIFICATION-RESULT.json").read_text(encoding="utf-8"))
    membership = json.loads((universe / "SS3-V2R1-MEMBERSHIP-FREEZE.json").read_text(encoding="utf-8"))
    final = json.loads((universe / "SS3-V2R1-FINAL-VALIDATION.json").read_text(encoding="utf-8"))
    freeze_path = universe / "SS3-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    implementation_sha = raw_sha(freeze_path)
    oracle_module = load_module(here / "ss3_r1_intention_oracle_builder.py")
    ids = [f"SS3-V2R1-S{s:02d}-C{i:03d}" for s in range(1, 9) for i in range(16)]
    generation_rows = generation["candidates"]
    candidate_checks = []
    i1_failures = i2_failures = 0
    for expected_id, row in zip(ids, generation_rows):
        bundle = here / "frozen-population" / "candidates" / expected_id
        study_seed, candidate_seed = derive_seeds(implementation_sha, row["stratum"], row["candidate_index"])
        transform = json.loads((bundle / "TRANSFORMATION.json").read_text(encoding="utf-8"))
        manifest = files_manifest(bundle)
        oracle = oracle_module.build(bundle)
        i1_failures += not oracle["state_evaluations"]["Tstar"]["I1"]
        i2_failures += not oracle["state_evaluations"]["Tstar"]["I2"]
        candidate_checks.append(all((row["candidate_id"] == expected_id, transform["candidate_id"] == expected_id, row["candidate_seed_sha256"] == candidate_seed == transform["candidate_seed_sha256"], row["study_seed_sha256"] == study_seed == transform["study_seed_sha256"], canonical_sha(manifest) == row["candidate_tree_sha256"], oracle["classification"] == ("COMMUTES" if row["stratum"] <= 4 else "CONFLICTS"), oracle["state_evaluations"]["T1"]["I1"], oracle["state_evaluations"]["T2"]["I2"], oracle["state_evaluations"]["Tstar"]["I1"], oracle["state_evaluations"]["Tstar"]["I2"])))
    universe_sha = canonical_sha([{"candidate_id": row["candidate_id"], "candidate_seed_sha256": row["candidate_seed_sha256"], "candidate_tree_sha256": row["candidate_tree_sha256"]} for row in generation_rows])
    expected_memberships = []
    for stratum in range(1, 9):
        rows = [row for row in qualification["results"] if row["stratum"] == stratum]
        rank = 0
        for row in rows:
            rank += 1
            label = "FORMAL" if rank <= 9 else "RESERVE" if rank <= 11 else "PILOT" if rank == 12 else "RETIRED"
            expected_memberships.append({"candidate_id": row["candidate_id"], "study": "SS3-V2", "population_revision": "R1", "stratum": stratum, "candidate_index": row["candidate_index"], "qualified_rank": rank, "membership": label, "rejection_reasons": []})
    membership_sha = canonical_sha(expected_memberships)
    controls = []
    for stratum in range(1, 9):
        path = here / "controls" / f"SS3-V2R1-CONTROL-S{stratum:02d}" / "CONTROL-EVIDENCE.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        controls.append(record["status"] == "PASS" and all(record["checks"].values()))
    script_hashes = all(raw_sha(here / name) == value for name, value in freeze["implementation_sha256"].items())
    r0_prefixes = [
        "studies/alva-substrate-studies-v2/deterministic-universe/frozen-universe/candidates/SS3-V2/",
        "studies/alva-substrate-studies-v2/deterministic-universe/frozen-universe/DETERMINISTIC-UNIVERSE-GENERATION-MANIFEST.json",
        "studies/alva-substrate-studies-v2/deterministic-universe/frozen-universe/DETERMINISTIC-UNIVERSE-QUALIFICATION-RESULT.json",
        "studies/alva-substrate-studies-v2/deterministic-universe/frozen-universe/DETERMINISTIC-UNIVERSE-MEMBERSHIP-FREEZE.json",
    ]
    changed = subprocess.run(["git", "-C", str(repo), "diff", "--name-only", START_HEAD], text=True, capture_output=True, check=True).stdout.splitlines()
    r0_modified = [path for path in changed if any(path.startswith(prefix) for prefix in r0_prefixes)]
    counts = Counter(row["membership"] for row in membership["memberships"])
    checks = {
        "implementation_hashes": script_hashes,
        "controls_8_of_8": len(controls) == 8 and all(controls),
        "exact_128_ids_order": len(generation_rows) == 128 and [row["candidate_id"] for row in generation_rows] == ids,
        "candidate_seeds_and_tree_hashes": len(candidate_checks) == 128 and all(candidate_checks),
        "universe_hash": universe_sha == generation["R1_universe_sha256"] == final["R1_universe_sha256"],
        "qualification_128_of_128": len(qualification["results"]) == 128 and all(row["qualified"] for row in qualification["results"]),
        "I1_I2_Tstar_all_pass": i1_failures == 0 and i2_failures == 0,
        "membership_hash_order_counts": membership["memberships"] == expected_memberships and membership_sha == membership["membership_sha256"] == final["R1_membership_sha256"] and counts == Counter({"FORMAL": 72, "RESERVE": 16, "PILOT": 8, "RETIRED": 32}),
        "all_quotas_satisfied": all(value["satisfied"] and value["qualified"] >= 12 for value in membership["quota"].values()),
        "R0_modified_files_zero": len(r0_modified) == 0,
        "model_calls_zero": generation["model_calls"] == qualification["model_calls"] == membership["model_calls"] == final["model_calls"] == 0,
        "pilot_formal_not_authorized": membership["pilot_execution"] == membership["formal_execution"] == "NOT_AUTHORIZED",
    }
    report = {"schema_version": "ss3-v2-r1-independent-validation-v1", "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks, "implementation_freeze_raw_sha256": implementation_sha, "controls_passed": sum(controls), "candidate_count": len(generation_rows), "I1_Tstar_failures": i1_failures, "I2_Tstar_failures": i2_failures, "R1_universe_sha256": universe_sha, "R1_membership_sha256": membership_sha, "membership_counts": dict(sorted(counts.items())), "R0_modified_files": r0_modified, "model_calls": 0, "responses_generation_requests": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    output = universe / "SS3-V2R1-INDEPENDENT-VALIDATION.json"
    output.write_bytes((json.dumps(report, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(json.dumps(report, indent=2))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
