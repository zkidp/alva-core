#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys


SCRIPT = Path(__file__).resolve()
STUDY = SCRIPT.parents[1]
REPO = SCRIPT.parents[3]
BUNDLE_ROOT = REPO / "experiments" / "spec-avail-00" / "phase-a-v2" / "bundles"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name: str) -> dict:
    return json.loads((STUDY / name).read_text(encoding="utf-8"))


def main() -> int:
    cases = load("CASES.json")["cases"]
    checks: dict[str, object] = {}
    checks["case_count_6_to_10"] = 6 <= len(cases) <= 10
    checks["case_ids_unique"] = len({case["id"] for case in cases}) == len(cases)

    bundle_checks = []
    for case in cases:
        capture_id = case["id"].replace("BCM-", "")
        tar = BUNDLE_ROOT / capture_id / "repo" / "tree.tar"
        issue = BUNDLE_ROOT / capture_id / "issue" / "issue.json"
        bundle_checks.append(
            {
                "id": case["id"],
                "tar_exists": tar.is_file(),
                "tar_sha256_matches": tar.is_file() and sha256(tar) == case["repo_tar_sha256"],
                "issue_exists": issue.is_file(),
                "public_source_matches": issue.is_file()
                and json.loads(issue.read_text(encoding="utf-8"))["html_url"] == case["issue_url"],
                "license_recorded": bool(case["license"]),
                "test_command_recorded": bool(case["tests"]),
            }
        )
    checks["bundle_checks"] = bundle_checks
    checks["all_bundle_checks_pass"] = all(
        all(value for key, value in row.items() if key != "id") for row in bundle_checks
    )

    qualification = load("results/CASE-QUALIFICATION.json")
    demonstrations = load("results/DEMONSTRATIONS.json")
    public_demo = load("results/PUBLIC-RECEIPT-DEMO.json")
    tool_trials = load("results/TOOL-TRIALS.json")
    checks["all_cases_reached_expected_disposition"] = (
        qualification["summary"]["expected_dispositions_obtained"] == len(cases)
    )
    checks["prototype_scenarios_pass"] = demonstrations["passed"] == demonstrations["tests"] == 10
    checks["public_case_demo_pass"] = public_demo["pass"] is True
    checks["three_local_conventional_tools_tried"] = len(tool_trials["local_trials"]) == 3
    checks["reference_patches_used"] = qualification["summary"]["reference_patches_read_or_used"]
    checks["experimental_provider_generation_calls"] = demonstrations["experimental_provider_generation_calls"]
    checks["codex_development_assistance_disclosed"] = demonstrations["codex_development_assistance"] is True
    checks["paid_batch_experiments"] = demonstrations["paid_batch_experiments"]

    tests = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "prototype/tests", "-v"],
        cwd=STUDY,
        capture_output=True,
        text=True,
        check=False,
    )
    checks["fresh_unit_test_exit_code"] = tests.returncode
    checks["fresh_unit_test_count"] = tests.stderr.count(" ... ok") + tests.stdout.count(" ... ok")

    required_true = [
        checks["case_count_6_to_10"],
        checks["case_ids_unique"],
        checks["all_bundle_checks_pass"],
        checks["all_cases_reached_expected_disposition"],
        checks["prototype_scenarios_pass"],
        checks["public_case_demo_pass"],
        checks["three_local_conventional_tools_tried"],
        checks["reference_patches_used"] == 0,
        checks["experimental_provider_generation_calls"] == 0,
        checks["codex_development_assistance_disclosed"],
        checks["paid_batch_experiments"] == 0,
        tests.returncode == 0,
        checks["fresh_unit_test_count"] == 10,
    ]
    result = {
        "schema": "alva.bcm.validation.v1",
        "status": "PASS" if all(required_true) else "FAIL",
        "checks": checks,
        "prototype_sha256": sha256(STUDY / "prototype" / "contract_receipt.py"),
        "decision": "EXISTING_TOOLS_SUFFICIENT_FOR_BOUNDED_NEED",
        "core_modified": False,
        "historical_evidence_modified": False,
        "paper_manuscripts_modified": False,
    }
    output = STUDY / "results" / "VALIDATION.json"
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
