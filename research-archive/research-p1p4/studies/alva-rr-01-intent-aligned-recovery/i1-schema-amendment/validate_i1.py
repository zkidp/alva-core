"""Read-only or recorded validation for RR-01-I1 phases."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

import runtime_i1 as i1


HERE = Path(__file__).resolve().parent


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(i1.REPO), *args], check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("pre-canary", "resume", "final"), required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    binding = json.loads((HERE / "INPUT-BINDINGS-I1.json").read_text(encoding="utf-8"))
    pre = json.loads((HERE / "PRECANARY-VALIDATION-I1.json").read_text(encoding="utf-8"))
    checks = {
        "branch_exact": git("branch", "--show-current") == binding["branch"],
        "incident_parent_is_ancestor": git("merge-base", "--is-ancestor", binding["incident_parent"], "HEAD") == "",
        "precanary_pass": pre["status"] == "PASS" and all(pre["checks"].values()),
        "code_hashes_exact": all(i1.sha_bytes((i1.REPO / path).read_bytes()) == expected for path, expected in binding["execution_code_hashes"].items()),
        "old_schema_preserved": i1.sha_bytes((i1.RR005 / "COMMON-TOOL-SCHEMAS.json").read_bytes()) == binding["old_common_tool_schema_sha256"],
        "new_schema_exact": i1.sha_bytes((HERE / "COMMON-TOOL-SCHEMAS-I1.json").read_bytes()) == binding["common_tool_schema_i1_sha256"],
        "schedule_byte_unchanged": (HERE / "SCHEDULE.json").read_bytes() == (HERE.parent / "SCHEDULE.json").read_bytes(),
        "core_clean": not subprocess.run(["git", "-C", str(i1.CORE_BINARY.parents[3]), "status", "--porcelain=v1"], capture_output=True, text=True, check=True).stdout.strip(),
    }
    if args.phase in ("resume", "final"):
        canary = json.loads((HERE / "PROVIDER-SCHEMA-CANARY.json").read_text(encoding="utf-8"))
        checks.update({"provider_canary_accepted": canary["accepted"] is True and canary["http_status"] == 200, "canary_separate_non_scientific": canary["scientific"] is False and not canary["contains_rr_task"] and not canary["contains_task_operation"] and not canary["contains_arm_information"]})
    if args.phase == "resume":
        branch = binding["branch"]
        remote = git("ls-remote", "origin", f"refs/heads/{branch}").split("\t")[0]
        checks.update({"research_clean": not git("status", "--porcelain=v1"), "origin_equals_head": remote == git("rev-parse", "HEAD")})
    if args.phase == "final":
        final = json.loads((HERE / "FINAL-VALIDATION-I1.json").read_text(encoding="utf-8"))
        checks.update({"final_validation_pass": final["status"] == "PASS" and all(final["checks"].values())})
    result = {"schema": "alva.rr01.i1.validation.v1", "phase": args.phase, "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks}
    if not args.check_only:
        (HERE / "VALIDATION-I1.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"phase": args.phase, "status": result["status"], "checks": len(checks)}))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
