#!/usr/bin/env python3
"""Freeze SS2 G3 mechanical provisioning without authorizing authorship."""

import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
ARTIFACTS = [
    "generate_ss2_g3_provisioning.py", "generate_mechanical_impact_oracle.py", "evaluate_repair_closure_fidelity.py", "freeze_ss2_g3_provisioning.py",
    "validate_ss2_g3_provisioning.py", "write_ss2_g3_changed_files.py", "CANDIDATE-SLOT-REGISTRY.json",
    "ROLE-PROVISIONING.json", "HUMAN-EXECUTION-IDENTITY-BINDING.json", "ALLOWED-INPUT-MANIFEST.json",
    "MECHANICAL-IMPACT-ORACLE-ALLOWED-INPUT-MANIFEST.json", "MECHANICAL-IMPACT-ORACLE-PIPELINE.json",
    "ROLE-ORDERING-FREEZE.json", "FRESHNESS-AND-HISTORICAL-EXCLUSION.json", "G3-PROVISIONING-STATUS.json",
    "schemas/HUMAN-EXECUTION-IDENTITY-BINDING.schema.json", "schemas/HUMAN-ROLE-ATTESTATION.schema.json",
    "schemas/HUMAN-AUTHOR-A-CANDIDATE.schema.json", "schemas/HUMAN-AUTHOR-B-CANDIDATE.schema.json",
    "schemas/HUMAN-REVIEWER-C-CANDIDATE.schema.json", "schemas/MECHANICAL-IMPACT-ORACLE.schema.json",
    "schemas/TASK-CORRECTNESS-ORACLE.schema.json", "schemas/REPAIR-CLOSURE-FIDELITY-RECORD.schema.json",
    "attestations/PRE-AUTHORING-AUTHOR_A.json", "attestations/PRE-AUTHORING-AUTHOR_B.json",
    "attestations/PRE-AUTHORING-REVIEWER_C.json",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


missing = [path for path in ARTIFACTS if not (HERE / path).is_file()]
if missing:
    raise SystemExit(f"HOLD_SS2_G3_MISSING_ARTIFACTS: {missing}")
record = {
    "schema_version": "ss2-g3-mechanical-provisioning-freeze-v1", "status": "FROZEN_PASS",
    "provisioning_parent_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
    "artifact_raw_sha256": {path: sha(HERE / path) for path in ARTIFACTS},
    "candidate_slots": 144, "per_stratum": 18, "candidate_scientific_content": 0,
    "human_scientific_role_execution": "NOT_STARTED", "private_human_bindings_confirmed": 0, "signed_attestations": 0,
    "SS2_G2_PER_CANDIDATE_FIDELITY": "PENDING_G3_CONTENT", "SS2_G2_OVERALL": "OPEN",
    "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED", "model_calls": 0,
}
(HERE / "SS2-G3-PROVISIONING-FREEZE.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({"status": record["status"], "artifact_count": len(ARTIFACTS)}, indent=2))
