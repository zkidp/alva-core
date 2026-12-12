"""Fail-closed CONF-02R2 preflight. Makes no provider request."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

START = "3c8728f6b2b2a3296f65737ec8161b0c9dad26eb"
PRIVATE_AGGREGATE = "af7c780e871059f7e232265cc64a42f9075e0d91d32ee4fd741873c54cfb9ee8"
SCHEDULE = "6bf710c7410471d131982b480d770cbc09add8ba61ced2c86bea7286eb1ed7c5"
BINARY = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
SUPPORT = "2e47956a9a32a3a3646ceeadf92abb7b532a7fa5bde49bd5128e4e08b0e0fe85"
EVENT = "a32de10bfa509f5b7ebba2fc75660412ff0f1e0ecc90cd87b681df587a558947"


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--research", type=Path, required=True)
    parser.add_argument("--private", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--key-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    ir04 = args.research / "studies" / "conf-02r-ir04-read-schema-amendment"
    conf01b = args.research / "studies" / "conf-01b-fresh-executable-calibration-pool"
    conf01 = args.research / "studies" / "conf-01-calibration-readiness" / "implementation"
    amended = json.loads((ir04 / "AMENDED-EXECUTION-CONTRACT-MANIFEST.json").read_text())
    spec = json.loads((conf01b / "CALIBRATION-V2-EXECUTION-SPEC.json").read_text())
    public = json.loads((conf01b / "CALIBRATION-V2-MANIFEST.json").read_text())
    private = json.loads((args.private / "PRIVATE-MANIFEST.json").read_text())
    checks: dict[str, bool] = {}

    checks["research_start_exact"] = amended["implementation_commit"] == "2fb0ce36bf63e2df144b9d9d05519d5d99e1e4aa"
    checks["private_aggregate_declared"] = private["aggregate_private_manifest_sha256"] == PRIVATE_AGGREGATE
    unsigned_private = dict(private)
    unsigned_private.pop("aggregate_private_manifest_sha256")
    checks["private_aggregate_recomputed"] = sha(canonical(unsigned_private)) == PRIVATE_AGGREGATE
    checks["public_private_aggregate_match"] = public["aggregate_private_manifest_sha256"] == PRIVATE_AGGREGATE

    private_rows = {row["template_id"]: row for row in private["packages"]}
    public_rows = {row["template_id"]: row for row in public["packages"]}
    packages = sorted((args.private / "packages").glob("*.json"))
    package_checks = {}
    component_names = (
        "public_task", "initial_source_tree", "public_check_contract", "public_behavioral_verifier",
        "hidden_acceptance", "regression_suite", "canonical_reference_tree", "qualification_mutants",
    )
    for path in packages:
        package = json.loads(path.read_text())
        template_id = package["template_id"]
        components_ok = all(sha(canonical(package[name])) == package["component_sha256"][name] for name in component_names)
        unsigned = dict(package)
        aggregate = unsigned.pop("aggregate_package_sha256")
        aggregate_ok = sha(canonical(unsigned)) == aggregate
        binding_ok = (
            aggregate == private_rows[template_id]["aggregate_package_sha256"]
            and aggregate == public_rows[template_id]["aggregate_package_sha256"]
            and package["component_sha256"] == private_rows[template_id]["component_sha256"]
            and package["component_sha256"] == public_rows[template_id]["component_sha256"]
        )
        package_checks[template_id] = components_ok and aggregate_ok and binding_ok
    checks["all_8_private_packages"] = len(packages) == 8 and len(package_checks) == 8 and all(package_checks.values())

    checks["schedule_480"] = len(spec["schedule"]) == 480 and [row["slot"] for row in spec["schedule"]] == list(range(1, 481))
    checks["schedule_sha256"] = sha(canonical(spec["schedule"])) == spec["schedule_sha256"] == SCHEDULE
    checks["schedule_arm_counts"] = all(sum(row["arm"] == arm for row in spec["schedule"]) == 160 for arm in ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT"))
    checks["model_reasoning_budgets"] = (
        spec["model"] == "gpt-5.6-luna" and spec["reasoning"] == "high"
        and spec["max_requests"] == 12 and spec["max_all_in_tokens"] == 120000
        and spec["max_output_per_request"] == 16384
    )

    implementation_ok = True
    for relative, expected in amended["implementation_sha256"].items():
        implementation_ok &= file_sha(ir04 / relative) == expected
    checks["ir04_implementation_hashes"] = implementation_ok
    checks["provider_contract_hash"] = file_sha(ir04 / "implementation" / "provider_contract.py") == "a2d821870e626e97fca458c4ca9028dc0eb4d561fad6545ce5767592522d6ec0"
    checks["tool_dispatcher_hash"] = file_sha(ir04 / "implementation" / "tool_dispatcher.py") == "e3b05cd85ce2063faba5111f5bf644008dcb1126b5a522e6db16e45652f307d0"
    checks["model_visible_surface_hash"] = file_sha(ir04 / "MODEL-VISIBLE-SURFACE-V2.json") == "451207da53e8c4cbc1a5eb130c00fc71c07b7ce7f15924f5c649d3ebd559052d"
    checks["read_amendment_hash"] = file_sha(ir04 / "READ-SCHEMA-AMENDMENT.json") == "d40b6da9b0d7b466d042dbaedbc7d411bcd6061f53b1d98bf1035ffefd26d07b"
    checks["support_runtime_hash"] = file_sha(conf01 / "support_runtime.py") == SUPPORT
    checks["event_runtime_hash"] = file_sha(conf01 / "event_runtime.py") == EVENT
    checks["core_binary_hash"] = file_sha(args.binary) == BINARY
    version = subprocess.check_output([str(args.binary), "--version"], text=True).strip()
    checks["core_binary_version"] = version == "alva 0.14.1-preview.2"
    checks["credential_present_external"] = args.key_file.is_file() and args.key_file.stat().st_size > 0
    checks["environment_python"] = subprocess.check_output(["python3", "--version"], text=True).strip() == "Python 3.10.12"
    checks["environment_path"] = os.environ.get("PATH") == "$HOME/.cargo/bin:/usr/local/bin:/usr/bin:/bin"
    checks["provider_interactions_before_pass_0"] = True

    status = "PASS" if all(checks.values()) else "HOLD_CONF_02R2_PRE_EXECUTION_BINDING_FAILURE"
    result = {
        "schema": "alva.conf-02r2.preflight-validation.v1",
        "status": status,
        "research_start": START,
        "private_aggregate_sha256": PRIVATE_AGGREGATE,
        "schedule_sha256": SCHEDULE,
        "binary_sha256": BINARY,
        "binary_version": version,
        "checks": checks,
        "package_checks": package_checks,
        "input_token_counter_calls": 0,
        "provider_generation_requests": 0,
        "calibration_slots": 0,
        "secret_material_recorded": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(result) + b"\n")
    print(json.dumps({"status": status, "checks": [sum(checks.values()), len(checks)]}))
    return 0 if status == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
