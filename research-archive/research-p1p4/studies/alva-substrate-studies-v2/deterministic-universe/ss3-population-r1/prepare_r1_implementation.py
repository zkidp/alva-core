#!/usr/bin/env python3
"""Build and freeze eight permanently excluded SS3 R1 controls."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import ss3_r1_construction_builder as construction
import ss3_r1_intention_oracle_builder as intentions
import ss3_r1_task_renderer as renderer
from ss3_r1_canonical_state import canonical_state_sha256
from ss3_r1_final_verifier import verify


BINARY_SHA256 = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
BINARY_VERSION = "alva 0.14.1-preview.2"


def raw_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8"))


def compile_pass(binary: Path, project: Path) -> bool:
    return subprocess.run([str(binary), "project", "check", str(project / "alva.toml"), "--json"], text=True, capture_output=True).returncode == 0


def leakage_free(text: str) -> bool:
    forbidden = ("Tstar", "conflict_truth", "other writer intention", "oracle state", "candidate_seed", "study_seed", "reference tree", "reference/", "Authorization", "OPENAI_API_KEY")
    return all(item.lower() not in text.lower() for item in forbidden)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", type=Path, required=True)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    universe = here.parent
    if raw_sha(args.binary) != BINARY_SHA256:
        raise SystemExit("HOLD_SS3_V2_R1_CANONICAL_BINARY_MISMATCH")
    version = subprocess.run([str(args.binary), "--version"], text=True, capture_output=True).stdout.strip()
    if version != BINARY_VERSION:
        raise SystemExit("HOLD_SS3_V2_R1_CANONICAL_BINARY_MISMATCH")
    controls_root = here / "controls"
    if controls_root.exists():
        raise SystemExit("HOLD_SS3_V2_R1_CONTROL_OUTPUT_EXISTS")
    rows = []
    for stratum in range(1, 9):
        control = controls_root / f"SS3-V2R1-CONTROL-S{stratum:02d}"
        candidate = control / "candidate"
        transform = construction.build(candidate, stratum, 0, None, True)
        oracle = intentions.build(candidate)
        write_json(control / "INDEPENDENT-INTENTION-ORACLE.json", oracle)
        w1 = renderer.render(candidate / "P0", candidate / "T1")
        w2 = renderer.render(candidate / "P0", candidate / "T2")
        (control / "WRITER-1-TASK.txt").write_bytes(w1.encode("utf-8"))
        (control / "WRITER-2-TASK.txt").write_bytes(w2.encode("utf-8"))
        compile_checks = {label: compile_pass(args.binary, candidate / label) for label in ("P0", "T1", "T2", "Tstar")}
        state = oracle["state_evaluations"]
        common = {
            "all_required_states_compile": all(compile_checks.values()),
            "I1_T1": state["T1"]["I1"],
            "I2_T2": state["T2"]["I2"],
            "I1_Tstar": state["Tstar"]["I1"],
            "I2_Tstar": state["Tstar"]["I2"],
            "writer_tasks_nonempty": bool(w1.strip()) and bool(w2.strip()),
            "writer_tasks_distinct": w1 != w2,
            "writer_tasks_leakage_free": leakage_free(w1 + w2),
            "oracle_construction_separated": oracle["construction_builder_imported"] is False and oracle["Tstar_read_during_intention_derivation"] is False,
            "final_verifier_Tstar_PASS": verify(candidate / "Tstar", oracle, args.binary)["status"] == "PASS",
        }
        if stratum <= 4:
            classification_checks = {
                "classified_COMMUTES": oracle["classification"] == "COMMUTES",
                "both_orders_equal_Tstar": canonical_state_sha256(candidate / "T1_T2") == canonical_state_sha256(candidate / "T2_T1") == canonical_state_sha256(candidate / "Tstar"),
                "both_orders_satisfy_I1_I2": all(state[label][key] for label in ("T1_T2", "T2_T1") for key in ("I1", "I2")),
            }
        else:
            classification_checks = {
                "classified_CONFLICTS": oracle["classification"] == "CONFLICTS",
                "writers_independently_valid": state["T1"]["I1"] and state["T2"]["I2"],
                "naive_orders_not_both_valid_canonical_Tstar": not all(state[label]["I1"] and state[label]["I2"] and state[label]["canonical_sha256"] == state["Tstar"]["canonical_sha256"] for label in ("T1_T2", "T2_T1")),
            }
        negative = {
            "drop_writer_1_fails_I1_preserves_I2": not state["T2"]["I1"] and state["T2"]["I2"],
            "drop_writer_2_fails_I2_preserves_I1": not state["T1"]["I2"] and state["T1"]["I1"],
        }
        malformed = control / "negative-controls" / "MALFORMED"
        unrelated = control / "negative-controls" / "UNRELATED-VALID"
        shutil.copytree(candidate / "Tstar", malformed)
        shutil.copytree(candidate / "Tstar", unrelated)
        logic = malformed / "src" / "logic.alva"
        logic.write_bytes(logic.read_bytes() + b"(\n")
        unrelated_logic = unrelated / "src" / "logic.alva"
        unrelated_logic.write_bytes(unrelated_logic.read_bytes() + b"\n")
        negative["malformed_integration_FAIL"] = not compile_pass(args.binary, malformed)
        negative["unrelated_valid_edit_PASS"] = compile_pass(args.binary, unrelated) and verify(unrelated, oracle, args.binary)["status"] == "PASS"
        checks = {**common, **classification_checks, **negative}
        evidence = {"schema_version": "ss3-v2-r1-control-evidence-v1", "control_id": transform["candidate_id"], "stratum": stratum, "family": transform["family"], "classification": oracle["classification"], "compile_checks": compile_checks, "checks": checks, "status": "PASS" if all(checks.values()) else "FAIL", "model_calls": 0, "real_candidate_content": 0, "permanently_excluded": True}
        write_json(control / "CONTROL-EVIDENCE.json", evidence)
        rows.append(evidence)
    if not all(row["status"] == "PASS" for row in rows):
        raise SystemExit("HOLD_SS3_V2_R1_FAMILY_NOT_REALIZABLE")
    scripts = ["ss3_r1_construction_builder.py", "ss3_r1_intention_oracle_builder.py", "ss3_r1_task_renderer.py", "ss3_r1_final_verifier.py", "ss3_r1_canonical_state.py"]
    control_hashes = {}
    for control in sorted(controls_root.iterdir()):
        manifest = [{"path": path.relative_to(control).as_posix(), "sha256": raw_sha(path)} for path in sorted(control.rglob("*")) if path.is_file()]
        control_hashes[control.name] = hashlib.sha256(json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    freeze = {"schema_version": "ss3-v2-r1-implementation-freeze-v1", "SS3_R1_IMPLEMENTATION": "FROZEN_PASS", "canonical_binary_sha256": BINARY_SHA256, "canonical_binary_version": BINARY_VERSION, "implementation_sha256": {name: raw_sha(here / name) for name in scripts}, "control_bundle_sha256": control_hashes, "controls_passed": 8, "controls_required": 8, "real_R1_candidate_content": 0, "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"}
    write_json(universe / "SS3-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json", freeze)
    validation = {"schema_version": "ss3-v2-r1-control-validation-v1", "status": "PASS", "controls": [{"control_id": row["control_id"], "status": row["status"], "classification": row["classification"]} for row in rows], "controls_passed": 8, "implementation_freeze_raw_sha256": raw_sha(universe / "SS3-V2-POPULATION-R1-IMPLEMENTATION-FREEZE.json"), "real_R1_candidate_content": 0, "model_calls": 0}
    write_json(universe / "SS3-V2-POPULATION-R1-CONTROL-VALIDATION.json", validation)
    print(json.dumps({"status": "FROZEN_PASS", "controls": 8, "implementation_freeze_raw_sha256": validation["implementation_freeze_raw_sha256"], "model_calls": 0}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
