#!/usr/bin/env python3
"""Prepare the hash-gated authoritative title/body input for Dataset A gold."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from typing import Any


STUDY = Path(__file__).resolve().parents[3]
REPO_ROOT = STUDY.parent
DATASET = STUDY / "dataset-a"
GOLD = DATASET / "gold"
DEFAULT_CAPTURE_ROOT = REPO_ROOT.parent / (
    REPO_ROOT.name + "-dataset-a-captures"
) / "dataset-a"
SELECTION_SHA256 = "8f9fa592d971f15b9cedfe39b0385f8ab239eb0bddebf18bae007003414ca1b7"
CANDIDATE_SHA256 = "65547732ab17b6cc0deeb51653b69a1fa61c2c3d858bd6685bbab1f2e1cca270"
CAPTURE_SHA256 = "0786baceeb7eda5cd81f6250bec5242607a71700497ab1328f9e7a5331c0df3b"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode(
        "utf-8"
    )
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as tmp:
        tmp.write(payload)
        temporary = Path(tmp.name)
    temporary.replace(path)


def verify_bundle(bundle: Path, metadata: dict[str, Any]) -> None:
    for relative, expected in metadata["member_hashes"].items():
        path = bundle / relative
        require(path.is_file(), f"missing capture member: {path}")
        require(sha256_file(path) == expected, f"capture member hash mismatch: {path}")
    require(
        sha256_file(bundle / "HASHES.sha256") == metadata["hashes_sha256"],
        f"HASHES.sha256 mismatch: {bundle.name}",
    )


def prepare(capture_root: Path) -> None:
    selection_path = DATASET / "SELECTION.json"
    candidate_path = DATASET / "CANDIDATE-MANIFEST.json"
    capture_path = DATASET / "CAPTURE-MANIFEST.json"
    require(sha256_file(selection_path) == SELECTION_SHA256, "selection hash mismatch")
    require(sha256_file(candidate_path) == CANDIDATE_SHA256, "candidate hash mismatch")
    require(sha256_file(capture_path) == CAPTURE_SHA256, "capture manifest hash mismatch")
    selection = load_json(selection_path)
    candidates = load_json(candidate_path)
    captures = load_json(capture_path)
    require(selection["terminal"] == "DATASET_A_SELECTION_COMPLETE", "selection not complete")
    require(selection["selected_count"] == 90, "selection count is not 90")
    by_candidate = {item["candidate_id"]: item for item in candidates["records"]}
    capture_by_candidate = {item["candidate_id"]: item for item in captures["records"]}
    records: list[dict[str, Any]] = []
    for index, selected in enumerate(selection["selected"], 1):
        candidate_id = selected["candidate_id"]
        candidate = by_candidate[candidate_id]
        capture_manifest = capture_by_candidate[candidate_id]
        require(candidate["result"] == "ELIGIBLE", f"selected candidate not eligible: {candidate_id}")
        require(candidate["repository_id"] == selected["repository_id"], f"repository mismatch: {candidate_id}")
        require(candidate["issue_number"] == selected["issue_number"], f"issue mismatch: {candidate_id}")
        require(candidate["base_commit_sha"] == selected["base_commit_sha"], f"base mismatch: {candidate_id}")
        bundle = capture_root / "bundles" / candidate_id
        metadata = load_json(bundle / "CAPTURE-METADATA.json")
        require(metadata == candidate["capture"], f"capture metadata mismatch: {candidate_id}")
        verify_bundle(bundle, metadata)
        issue_bytes = (bundle / "issue" / "issue.json").read_bytes()
        issue = json.loads(issue_bytes.decode("utf-8"))
        body_bytes = (bundle / "issue" / "body.txt").read_bytes()
        body = body_bytes.decode("utf-8")
        require(body == (issue.get("body") or ""), f"body extraction mismatch: {candidate_id}")
        require(issue["number"] == candidate["issue_number"], f"captured issue identity mismatch: {candidate_id}")
        require(issue.get("title") == candidate["title"], f"captured title mismatch: {candidate_id}")
        require(metadata["bundle_manifest_sha256"] == selected["bundle_manifest_sha256"], f"bundle hash mismatch: {candidate_id}")
        supporting_hashes = {
            relative: digest
            for relative, digest in metadata["member_hashes"].items()
            if relative not in {"issue/issue.json", "issue/body.txt"}
        }
        records.append(
            {
                "workload_id": f"W{index:03d}",
                "selection_order": index,
                "candidate_id": candidate_id,
                "domain": candidate["domain"],
                "order_within_domain": candidate["order_within_domain"],
                "repository_id": candidate["repository_id"],
                "repository": candidate["canonical_full_name_at_acquisition"],
                "issue_number": candidate["issue_number"],
                "base_commit_sha": candidate["base_commit_sha"],
                "bundle_manifest_sha256": metadata["bundle_manifest_sha256"],
                "identity_hash_gate": "PASS",
                "member_hash_gate": "PASS",
                "authoritative_evidence": {
                    "title": issue.get("title") or "",
                    "body": body,
                    "title_source": "captured issue/issue.json",
                    "body_source": "captured issue/body.txt",
                    "issue_json_sha256": metadata["member_hashes"]["issue/issue.json"],
                    "body_sha256": metadata["member_hashes"]["issue/body.txt"],
                },
                "supporting_material": {
                    "semantic_role": "SUPPORTING_ONLY_OR_EXECUTABLE_WITNESS",
                    "may_add_normative_commitment": False,
                    "member_hashes": supporting_hashes,
                },
                "semantic_contents_interpreted_during_preparation": "NO",
            }
        )
    require(len(records) == 90, "gold input count is not 90")
    require(len({item["candidate_id"] for item in records}) == 90, "duplicate candidate")
    payload = {
        "schema_version": 1,
        "authorization": "DATASET_A_SEMANTIC_GOLD_ADJUDICATION_AUTHORIZED",
        "source_selection_sha256": SELECTION_SHA256,
        "source_candidate_manifest_sha256": CANDIDATE_SHA256,
        "source_capture_manifest_sha256": CAPTURE_SHA256,
        "workload_count": 90,
        "authoritative_evidence_rule": "title/body only",
        "supporting_material_rule": "comments/repository/tests cannot add target-state normative commitments",
        "hash_identity_gate": "PASS_90_OF_90",
        "semantic_contents_interpreted_during_preparation": "NO",
        "records": records,
    }
    write_json(GOLD / "GOLD-INPUT-MANIFEST.json", payload)
    print("gold_input_gate=PASS")
    print("workloads=90")
    print("identity_hash_gates=90/90")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture-root", type=Path, default=DEFAULT_CAPTURE_ROOT)
    args = parser.parse_args()
    prepare(args.capture_root.resolve())


if __name__ == "__main__":
    main()
