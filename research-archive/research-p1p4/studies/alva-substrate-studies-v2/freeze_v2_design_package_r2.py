#!/usr/bin/env python3
"""Bind exact Reviewer-Amendment-01 R2 bytes without self-approval."""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]
ARTIFACTS = [
    "CROSS-STUDY-SUPERSESSION-01.json",
    "V2-REVIEWER-AMENDMENT-01.md",
    "SOLO-RESEARCHER-CONSTRUCTION-PROTOCOL-V2.md",
    "RANDOMNESS-DERIVATION-SPEC.json",
    "INDEPENDENT-ORACLE-QUALIFICATION-SPEC-V2.md",
    "COMMON-SUBSTRATE-FREEZE.json",
    "GENERATIVE-BENCHMARK-SPEC-V2.md",
    "V2-OPERATIVE-PROTOCOL-RESOLVER.json",
    "SS1-V2-PREREG.md",
    "SS2-V2-PREREG.md",
    "SS3-V2-PREREG.md",
    "POWER-AND-REPRODUCIBILITY-VALIDATION.json",
    "generate_v2_operative_resolver.py",
    "validate_substrate_studies_v2.py",
    "freeze_v2_design_package_r2.py",
    "write_v2_amendment_01_changed_files.py",
    "SUBSTRATE-STUDIES-V2-DESIGN-VALIDATION-R2.json"
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


missing = [name for name in ARTIFACTS if not (ROOT / name).is_file()]
if missing:
    raise SystemExit(f"missing R2 artifacts: {missing}")
record = {
    "schema_version": "alva-substrate-studies-v2-design-package-manifest-r2",
    "status": "R2_BYTES_BOUND_FOR_NARROW_REVIEW_NOT_APPROVED",
    "supersedes_manifest_for_current_review": "SUBSTRATE-STUDIES-V2-DESIGN-PACKAGE-MANIFEST.json",
    "historical_manifest_preserved": True,
    "parent_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
    "artifact_raw_sha256": {name: sha(ROOT / name) for name in ARTIFACTS},
    "blockers_addressed": ["public entropy anti-seed-shopping", "independent oracle path", "operative resolver and SS3 aggregation"],
    "common_substrate": "HOLD_PENDING_ONE_BINARY_CROSS_STUDY_QUALIFICATION",
    "statistical_requalification": "PENDING",
    "generator_implementation": "NOT_AUTHORIZED",
    "task_generation": "NOT_AUTHORIZED",
    "model_calls": 0,
    "pilot": "NOT_AUTHORIZED",
    "formal": "NOT_AUTHORIZED"
}
(ROOT / "SUBSTRATE-STUDIES-V2-DESIGN-PACKAGE-MANIFEST-R2.json").write_text(
    json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
)
print(json.dumps({"status": record["status"], "artifacts": len(ARTIFACTS)}, indent=2))
