"""RR-01-I2 pre-salvage, resumption, and final validation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

import runtime_i2 as i2


HERE = Path(__file__).resolve().parent


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(i2.REPO), *args], check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("pre-salvage", "resume", "final"), required=True)
    parser.add_argument("--private-root", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    binding = json.loads((HERE / "INPUT-BINDINGS-I2.json").read_text(encoding="utf-8"))
    eligibility = json.loads((HERE / "SALVAGE-ELIGIBILITY-I2.json").read_text(encoding="utf-8"))
    checks = {"branch_exact": git("branch", "--show-current") == binding["branch"], "i2_base_ancestor": git("merge-base", "--is-ancestor", binding["i2_base"], "HEAD") == "", "code_hashes_exact": all(i2.sha_bytes((i2.REPO / path).read_bytes()) == expected for path, expected in binding["execution_code_hashes"].items()), "salvage_eligibility_all_pass": eligibility["status"] == "PASS" and all(eligibility["checks"].values()), "schema_i1_unchanged": i2.sha_bytes((HERE.parent / "i1-schema-amendment" / "COMMON-TOOL-SCHEMAS-I1.json").read_bytes()) == binding["common_tool_schema_i1_sha256"], "schedule_unchanged": (HERE / "SCHEDULE.json").read_bytes() == (HERE.parent / "i1-schema-amendment" / "SCHEDULE.json").read_bytes(), "model_facing_equivalence": json.loads((HERE / "MODEL-FACING-EQUIVALENCE-I2.json").read_text(encoding="utf-8"))["status"] == "PASS", "predialogue_equivalence": json.loads((HERE / "PRE-DIALOGUE-CODE-EQUIVALENCE-I2.json").read_text(encoding="utf-8"))["status"] == "PASS"}
    if args.phase in ("resume", "final"):
        if args.private_root is None:
            raise RuntimeError("PRIVATE_ROOT_REQUIRED")
        provenance = json.loads((args.private_root / "slot-001" / "SALVAGE-PROVENANCE-I2.json").read_text(encoding="utf-8"))
        tests = json.loads((HERE / "ZERO-MODEL-TERMINALIZATION-TESTS.json").read_text(encoding="utf-8"))
        checks.update({"slot001_blind_salvage_valid": (args.private_root / "slot-001" / "summary.json").is_file() and provenance["provider_rerun"] is False and provenance["model_rerun"] is False, "zero_model_terminalization_tests": tests["status"] == "PASS"})
    if args.phase == "resume":
        remote = git("ls-remote", "origin", f"refs/heads/{binding['branch']}").split("\t")[0]
        checks.update({"research_clean": not git("status", "--porcelain=v1"), "origin_equals_head": remote == git("rev-parse", "HEAD")})
    if args.phase == "final":
        final = json.loads((HERE / "FINAL-VALIDATION-I2.json").read_text(encoding="utf-8"))
        checks["final_validation_pass"] = final["status"] == "PASS" and all(final["checks"].values())
    result = {"schema": "alva.rr01.i2.validation.v1", "phase": args.phase, "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks}
    if not args.check_only:
        (HERE / "VALIDATION-I2.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"phase": args.phase, "status": result["status"], "checks": len(checks)}))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
