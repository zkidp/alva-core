#!/usr/bin/env python3
"""Build and validate the zero-call VNext-03 developmental freeze."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

OLD = "d95b0b97b8817517a8eb60cdab945aa0ff070f4e"
NEW = "e16cd38dc57723817df9637994d4bb566be1b310"
OLD_BINARY_SHA256 = "059ae17f0edfd2cc323746509807f4358af52e66f850aab45393c1e236d0bec2"
NEW_BINARY_SHA256 = "5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
MODEL = "gpt-5.6-luna"
INTERLEAVINGS = ["W1_THEN_W2", "W2_THEN_W1", "CONCURRENT"]
ARMS = ["OLD", "NEW"]
ROLES = ["WRITER_1", "WRITER_2"]
DOMAIN = "ALVA-VNEXT-03-DEVELOPMENTAL-SCHEDULE-V1"
COMMON = """You are an autonomous coding agent in a developmental software-modification comparison.

Complete only your public writer assignment using the project state and local tools exposed in this session. Inspect before editing, make the smallest correct change, check the project, and continue through a stale-commit recovery when one is reported. Do not use external network access or assume access to another writer's assignment, hidden intentions, reference states, or evaluator material. When complete, call finish with a concise status.
"""


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def write_json(path: Path, value: object) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
    path.write_bytes(data)
    return sha_bytes(data)


def tool(name: str, description: str, properties: dict, required: list[str]) -> dict:
    return {"type": "function", "name": name, "description": description,
            "parameters": {"type": "object", "additionalProperties": False,
                           "properties": properties, "required": required}}


def tool_surfaces() -> dict[str, list[dict]]:
    string = {"type": "string"}
    boolean = {"type": "boolean"}
    common = [
        tool("inspect_project", "Read all public ALVA source files and run the project check.", {}, []),
        tool("apply_text_patch", "Transactionally replace one complete public source file; an invalid result is rolled back.",
             {"path": string, "content": string}, ["path", "content"]),
        tool("check_project", "Run the compiler/project check on the current visible state.", {}, []),
        tool("commit", "Seal the writer's proposed state. Integration may report a stale conflict later.", {}, []),
        tool("finish", "Finish this writer session.", {"status": string}, ["status"]),
    ]
    recovery = [
        tool("inspect_recovery_context", "Inspect the bounded context created after this writer's stale commit.", {}, []),
        tool("begin_recovery", "Rebind recovery to the current authoritative revision without claiming verification.", {}, []),
    ]
    return {"OLD": common, "NEW": common + recovery}


def target_of(task: str) -> str:
    matches = re.findall(r"\bdemo\.[a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*\b", task)
    if not matches:
        raise ValueError("public assignment has no qualified target")
    return matches[0]


def build(root: Path) -> dict:
    here = Path(__file__).resolve().parent
    du = root / "studies/alva-substrate-studies-v2/deterministic-universe"
    membership_path = du / "SS3-V2R1-MEMBERSHIP-FREEZE.json"
    membership = json.loads(membership_path.read_text(encoding="utf-8"))["memberships"]
    candidates = sorted(x["candidate_id"] for x in membership
                        if x["membership"] == "FORMAL" and x["stratum"] in (6, 7))
    if len(candidates) != 18:
        raise RuntimeError(f"expected 18 S06/S07 formal tasks, got {len(candidates)}")
    qroot = du / "ss3-population-r1/frozen-population/qualification-evidence"
    surfaces = tool_surfaces()
    rows = []
    packages = []
    ordinal = 0
    for candidate in candidates:
        for interleaving in INTERLEAVINGS:
            for arm in ARMS:
                for role in ROLES:
                    ordinal += 1
                    role_num = "1" if role == "WRITER_1" else "2"
                    task_path = qroot / candidate / f"WRITER-{role_num}-TASK.txt"
                    assignment = task_path.read_text(encoding="utf-8")
                    identity = f"{candidate}|{interleaving}|{arm}|{role}"
                    session_id = "LUNA-VNEXT03-" + sha_bytes((DOMAIN + "|" + identity).encode())[:24].upper()
                    row = {"execution_ordinal": ordinal, "session_id": session_id,
                           "candidate_id": candidate, "stratum": int(re.search(r"-S(\d+)-", candidate).group(1)),
                           "interleaving": interleaving, "arm": arm, "agent_role": role}
                    package = {**row, "study": "VNext-03", "developmental_only": True,
                               "common_instructions": COMMON, "writer_assignment": assignment,
                               "original_target": target_of(assignment),
                               "obligation_extraction": "verbatim_public_writer_assignment",
                               "original_obligations": [assignment], "tools": surfaces[arm],
                               "model": MODEL, "reasoning_effort": "high",
                               "budget": {"session_total_tokens_max": 120000,
                                          "session_output_tokens_max": 32768,
                                          "session_wallclock_seconds": 1200}}
                    rows.append(row)
                    packages.append(package)
    schedule = {"schema_version": "alva-vnext03-schedule-v1", "domain": DOMAIN,
                "rows": rows, "counts": {"tasks": 18, "groups": 108, "agent_role_sessions": 216}}
    schedule_sha = write_json(here / "freeze/VNEXT-03-SCHEDULE.json", schedule)
    surface_sha = write_json(here / "freeze/VNEXT-03-TOOL-SURFACES.json", surfaces)
    package_dir = here / "visible-packages"
    package_entries = []
    for package in packages:
        path = package_dir / f"{package['session_id']}.json"
        digest = write_json(path, package)
        package_entries.append({"session_id": package["session_id"], "sha256": digest})
    package_manifest_sha = write_json(here / "freeze/VNEXT-03-VISIBLE-PACKAGE-MANIFEST.json",
                                      {"schema_version": "alva-vnext03-package-manifest-v1", "entries": package_entries})
    protocol = {
        "schema_version": "alva-vnext03-protocol-freeze-v1", "status": "FROZEN_READY_ZERO_CALL",
        "classification": "DEVELOPMENTAL_REGRESSION_NOT_CONFIRMATORY",
        "core_commits": {"OLD": OLD, "NEW": NEW},
        "binary_sha256": {"OLD": OLD_BINARY_SHA256, "NEW": NEW_BINARY_SHA256}, "model": MODEL,
        "reasoning": {"effort": "high"}, "provider": "OpenAI Responses API",
        "interleavings": INTERLEAVINGS, "task_ids": candidates,
        "counts": schedule["counts"], "max_concurrent_provider_sessions": 4,
        "budgets": {"per_session_total_tokens": 120000, "per_session_output_tokens": 32768,
                    "per_session_wallclock_seconds": 1200, "aggregate_usd_ceiling": 50.0},
        "obligation_extraction": "copy the complete public writer assignment verbatim into a one-element original_obligations array before mutation; original_target is the first qualified demo.<module>.<entity> token",
        "arm_difference": "NEW alone exposes inspect_recovery_context and begin_recovery after host reproduction of a stale commit using the actual pinned runtime",
        "recovery": {"maximum_cycles_per_group": 1, "actor": "stale_writer",
                     "other_writer_assignment_visible": False, "hidden_oracle_visible": False},
        "primary_outcome": "final integrated state passes COMPILER, I1, I2, STRUCTURAL, and BEHAVIORAL host-side predicates",
        "secondary_outcomes": ["joint_intent_success", "recovery_started", "recovery_action_succeeded",
            "recovery_verification_result", "recovery_cycles", "stale_rejection_count", "tool_calls",
            "provider_requests", "tokens", "budget_exhaustion", "invalid_integration", "partial_application"],
        "thresholds": "NONE_DESCRIPTIVE_DEVELOPMENTAL", "batch_patch": "DEFERRED",
        "fresh_confirmatory_benchmark": "NOT_STARTED", "hidden_I1_I2": "HOST_SIDE_EVALUATOR_ONLY",
        "private_artifacts": "private-run ignored; raw responses and full histories are not committed",
    }
    protocol_sha = write_json(here / "freeze/VNEXT-03-PROTOCOL.json", protocol)
    freeze = {"schema_version": "alva-vnext03-freeze-v1", "status": "FROZEN_READY_ZERO_CALL",
              "protocol_sha256": protocol_sha, "schedule_sha256": schedule_sha,
              "tool_surfaces_sha256": surface_sha, "visible_package_manifest_sha256": package_manifest_sha,
              "membership_freeze_sha256": sha_file(membership_path), "model_calls": 0}
    freeze_sha = write_json(here / "freeze/VNEXT-03-FREEZE.json", freeze)
    return {"status": "PASS", "freeze_sha256": freeze_sha, "schedule_sha256": schedule_sha,
            "positions": len(rows), "groups": 108, "model_calls": 0}


def check(root: Path) -> dict:
    here = Path(__file__).resolve().parent
    freeze = json.loads((here / "freeze/VNEXT-03-FREEZE.json").read_text(encoding="utf-8"))
    schedule = json.loads((here / "freeze/VNEXT-03-SCHEDULE.json").read_text(encoding="utf-8"))
    packages = json.loads((here / "freeze/VNEXT-03-VISIBLE-PACKAGE-MANIFEST.json").read_text(encoding="utf-8"))["entries"]
    rows = schedule["rows"]
    checks = {
        "positions_216": len(rows) == 216,
        "unique_sessions": len({x["session_id"] for x in rows}) == 216,
        "groups_108": len({(x["candidate_id"], x["interleaving"], x["arm"]) for x in rows}) == 108,
        "two_roles_each": all(Counter(x["agent_role"] for x in rows if (x["candidate_id"], x["interleaving"], x["arm"]) == key) == Counter(ROLES)
                              for key in {(x["candidate_id"], x["interleaving"], x["arm"]) for x in rows}),
        "package_hashes": all(sha_file(here / "visible-packages" / f"{x['session_id']}.json") == x["sha256"] for x in packages),
        "protocol_bound": freeze["protocol_sha256"] == sha_file(here / "freeze/VNEXT-03-PROTOCOL.json"),
        "schedule_bound": freeze["schedule_sha256"] == sha_file(here / "freeze/VNEXT-03-SCHEDULE.json"),
        "zero_calls": freeze["model_calls"] == 0,
    }
    result = {"schema_version": "alva-vnext03-freeze-validation-v1",
              "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks, "model_calls": 0}
    write_json(here / "freeze/VNEXT-03-FREEZE-VALIDATION.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    result = check(root) if args.check else build(root)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
