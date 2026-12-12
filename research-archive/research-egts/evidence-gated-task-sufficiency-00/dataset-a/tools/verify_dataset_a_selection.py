#!/usr/bin/env python3
"""Offline verifier for the frozen Dataset A mechanical selection records."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


STUDY = Path(__file__).resolve().parents[2]
REPO_ROOT = STUDY.parent
DATASET = STUDY / "dataset-a"
DEFAULT_CAPTURE_ROOT = REPO_ROOT.parent / (
    REPO_ROOT.name + "-dataset-a-captures"
) / "dataset-a"
PROTOCOL_SHA256 = "42ae049e420f20be88ac26ea5b7c0c07e5af9ac369b69ab8854ef4eb7678dd98"
IDENTITY_AUDIT_SHA256 = "5292b0368e86ab79c96ae383628b15c3691a61734d4120201656e190a81be184"

TASK_LABELS = {
    "bug",
    "enhancement",
    "feature",
    "feature request",
    "type: bug",
    "type: enhancement",
    "kind/bug",
    "kind/feature",
}
BASE_JUNK = re.compile(
    r"(\?\s*$)|^\s*(cut|publish|release|bump|homebrew|update|merge|backport|rebase)\b"
    r"|registered successfully|revive|please|thanks|thank you|hello|welcome|spam|"
    r"build\(deps\)|dependabot|meta ai|app store|android|ios|windows phone|"
    r"issue #\d+ created|auto-generated|automated|created by github|saddle lake|"
    r"^\s*(how|why|when|which|what|can i|is it|does it|any plan|roadmap)\b",
    re.I,
)
QUESTION_WORDS = (
    "how",
    "why",
    "when",
    "which",
    "what",
    "can",
    "could",
    "is",
    "are",
    "do",
    "does",
    "should",
    "would",
    "may",
    "might",
    "possible",
)
META_SUBSTRINGS = (
    "please",
    "thanks",
    "thank you",
    "hello",
    "welcome",
    "spam",
    "any update",
    "status",
    "eta",
    "roadmap",
    "any plan",
)
JUNK_TERMINALS = {
    "BASE_JUNK_REGEX",
    "EMPTY_TITLE",
    "QUESTION_FORM_CONTAINS_QUESTION_MARK",
    "QUESTION_FORM_PREFIX",
    "META_OR_CONTRIBUTION",
}
NON_SURVIVE_TERMINALS = JUNK_TERMINALS | {
    "NO_PRE_T0_BASE_COMMIT",
    "NO_ACCEPTANCE_TEST_ARTIFACT",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def hash_uncompressed_gzip(path: Path) -> str:
    digest = hashlib.sha256()
    with gzip.open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def load_gzip_json(path: Path) -> tuple[Any, bytes]:
    with gzip.open(path, "rb") as stream:
        payload = stream.read()
    return json.loads(payload.decode("utf-8")), payload


def write_json(path: Path, value: Any) -> None:
    data = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode(
        "utf-8"
    )
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as tmp:
        tmp.write(data)
        temporary = Path(tmp.name)
    temporary.replace(path)


def write_text(path: Path, value: str) -> None:
    data = (value.rstrip() + "\n").encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as tmp:
        tmp.write(data)
        temporary = Path(tmp.name)
    temporary.replace(path)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def task_label_match(labels: list[str]) -> bool:
    return any((label or "").lower().strip() in TASK_LABELS for label in labels)


def junk_reason(title: str | None) -> str | None:
    value = title or ""
    if BASE_JUNK.search(value):
        return "BASE_JUNK_REGEX"
    normalized = value.lower().strip()
    if normalized == "":
        return "EMPTY_TITLE"
    if "?" in normalized:
        return "QUESTION_FORM_CONTAINS_QUESTION_MARK"
    prefixes = "|".join(map(re.escape, QUESTION_WORDS))
    if re.match(rf"^(?:{prefixes})(?:\W|$)", normalized):
        return "QUESTION_FORM_PREFIX"
    if re.match(r"^(any plan|roadmap)(?:\W|$)", normalized):
        return "QUESTION_FORM_PREFIX"
    if any(item in normalized for item in META_SUBSTRINGS):
        return "META_OR_CONTRIBUTION"
    return None


def verify_first_survivor_traces(
    candidates: dict[str, Any], capture_root: Path
) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    eligible_verified = 0
    no_candidate_verified = 0
    total_trace_entries = 0
    for record in candidates["records"]:
        source_order = record["source_order"]
        source_id = f"S{source_order:03d}"
        mechanics = capture_root / "mechanics" / source_id
        metadata_path = mechanics / "open-issue-metadata.json.gz"
        trace_path = mechanics / "screen-trace.json.gz"
        require(metadata_path.is_file(), f"missing issue metadata: {source_id}")
        require(trace_path.is_file(), f"missing screen trace: {source_id}")
        require(
            sha256_file(metadata_path) == record["issue_metadata_snapshot_sha256"],
            f"issue metadata compressed hash mismatch: {source_id}",
        )
        require(
            sha256_file(trace_path) == record["screen_trace_sha256"],
            f"screen trace hash mismatch: {source_id}",
        )
        issues, issue_payload = load_gzip_json(metadata_path)
        trace, _ = load_gzip_json(trace_path)
        require(isinstance(issues, list), f"issue metadata is not a list: {source_id}")
        require(isinstance(trace, list), f"screen trace is not a list: {source_id}")
        require(
            sha256_bytes(issue_payload) == record["issue_metadata_payload_sha256"],
            f"issue metadata payload hash mismatch: {source_id}",
        )
        require(
            len(issues) == record["open_non_pr_issue_count"],
            f"open issue count mismatch: {source_id}",
        )
        expected_metadata_order = sorted(
            issues, key=lambda item: (item["created_at"], item["number"]), reverse=True
        )
        require(issues == expected_metadata_order, f"metadata total order mismatch: {source_id}")
        require(
            len({item["number"] for item in issues}) == len(issues),
            f"duplicate issue number in metadata: {source_id}",
        )
        group_a = [item for item in issues if task_label_match(item["labels"])]
        group_b = [item for item in issues if not task_label_match(item["labels"])]
        expected_scan = [("A", item) for item in group_a] + [
            ("B", item) for item in group_b
        ]
        require(
            len(trace) <= len(expected_scan),
            f"trace longer than A+B sequence: {source_id}",
        )
        for position, (entry, expected) in enumerate(zip(trace, expected_scan), 1):
            expected_partition, issue = expected
            require(entry["scan_position"] == position, f"scan position mismatch: {source_id}")
            require(entry["partition"] == expected_partition, f"partition mismatch: {source_id}")
            require(entry["issue_number"] == issue["number"], f"issue sequence mismatch: {source_id}")
            require(entry["created_at"] == issue["created_at"], f"created_at mismatch: {source_id}")
            terminal = entry.get("terminal_screen")
            require(
                terminal in NON_SURVIVE_TERMINALS | {"SURVIVES_ALL_SCREENS"},
                f"unknown terminal screen: {source_id}/{position}",
            )
            expected_junk = junk_reason(issue["title"])
            if expected_junk is not None:
                require(
                    terminal == expected_junk,
                    f"independent JUNK result mismatch: {source_id}/{position}",
                )
            else:
                require(
                    terminal not in JUNK_TERMINALS,
                    f"trace claims JUNK for non-JUNK title: {source_id}/{position}",
                )

        survivors = [
            entry for entry in trace if entry.get("terminal_screen") == "SURVIVES_ALL_SCREENS"
        ]
        observed_counts = Counter(
            entry["terminal_screen"]
            for entry in trace
            if entry["terminal_screen"] != "SURVIVES_ALL_SCREENS"
        )
        require(
            dict(sorted(observed_counts.items())) == record["screen_counts"],
            f"screen count mismatch: {source_id}",
        )
        if record["result"] == "ELIGIBLE":
            require(len(survivors) == 1, f"eligible survivor count is not one: {source_id}")
            require(trace[-1] == survivors[0], f"survivor is not final inspected issue: {source_id}")
            require(
                all(entry["terminal_screen"] in NON_SURVIVE_TERMINALS for entry in trace[:-1]),
                f"pre-survivor trace has non-terminal entry: {source_id}",
            )
            chosen = expected_scan[len(trace) - 1][1]
            require(chosen["number"] == record["issue_number"], f"chosen issue mismatch: {source_id}")
            require(chosen["title"] == record["title"], f"chosen title mismatch: {source_id}")
            require(chosen["created_at"] == record["created_at"], f"chosen time mismatch: {source_id}")
            require(chosen["labels"] == record["labels"], f"chosen labels mismatch: {source_id}")
            require(len(trace) == record["scan_position"], f"chosen scan position mismatch: {source_id}")
            require(trace[-1]["partition"] == record["partition"], f"chosen partition mismatch: {source_id}")
            require(
                trace[-1]["base_commit_sha"] == record["base_commit_sha"],
                f"chosen base commit mismatch: {source_id}",
            )
            require(
                trace[-1]["acceptance_artifact_first_match"]
                == record["acceptance_artifact_first_match"],
                f"chosen acceptance artifact mismatch: {source_id}",
            )
            eligible_verified += 1
            property_result = "PASS_ELIGIBLE_FIRST_AND_UNIQUE_SURVIVOR"
        else:
            require(
                record.get("reason") == "NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS",
                f"unsupported NO_CANDIDATE mechanics case: {source_id}",
            )
            require(len(trace) == len(expected_scan), f"NO_CANDIDATE trace incomplete: {source_id}")
            require(not survivors, f"NO_CANDIDATE trace contains survivor: {source_id}")
            require(
                all(entry["terminal_screen"] in NON_SURVIVE_TERMINALS for entry in trace),
                f"NO_CANDIDATE trace has non-terminal entry: {source_id}",
            )
            no_candidate_verified += 1
            property_result = "PASS_NO_CANDIDATE_FULL_A_B_TRACE_NO_SURVIVOR"
        total_trace_entries += len(trace)
        results.append(
            {
                "source_order": source_order,
                "candidate_id": record["candidate_id"],
                "repository_id": record["repository_id"],
                "result": record["result"],
                "open_issue_metadata_count": len(issues),
                "a_count": len(group_a),
                "b_count": len(group_b),
                "trace_entry_count": len(trace),
                "chosen_issue_number": record.get("issue_number"),
                "metadata_snapshot_sha256": record["issue_metadata_snapshot_sha256"],
                "screen_trace_sha256": record["screen_trace_sha256"],
                "verification": property_result,
            }
        )
    require(eligible_verified == 100, "eligible trace verification count is not 100")
    require(no_candidate_verified == 8, "NO_CANDIDATE trace verification count is not 8")
    return {
        "schema_version": 1,
        "status": "FIRST_SURVIVOR_TRACE_AUDIT_PASS",
        "source_traces_verified": len(results),
        "eligible_first_survivor_traces_verified": eligible_verified,
        "no_candidate_full_traces_verified": no_candidate_verified,
        "total_trace_entries_verified": total_trace_entries,
        "a_b_order_reconstructed_from_frozen_metadata": True,
        "compressed_mechanics_hashes_verified": True,
        "issue_metadata_payload_hashes_verified": True,
        "junk_predicate_independently_recomputed": True,
        "first_survivor_trace_verification": "PASS",
        "semantic_contents_interpreted": "NO",
        "records": results,
    }


def verify_record_hashes() -> None:
    freeze = (DATASET / "DATASET-A-SELECTION-FREEZE.md").read_text(
        encoding="utf-8"
    )
    matches = re.findall(r"^([0-9a-f]{64})  ([A-Za-z0-9.-]+)$", freeze, re.M)
    require(len(matches) == 8, "freeze record does not contain 8 record hashes")
    for expected, name in matches:
        require(sha256_file(DATASET / name) == expected, f"record hash mismatch: {name}")


def verify_raw_captures(candidates: dict[str, Any], capture_root: Path) -> str:
    eligible = [item for item in candidates["records"] if item["result"] == "ELIGIBLE"]
    aggregate_rows: list[str] = []
    for item in eligible:
        bundle = capture_root / "bundles" / item["candidate_id"]
        metadata = load_json(bundle / "CAPTURE-METADATA.json")
        require(metadata == item["capture"], f"capture state mismatch: {item['candidate_id']}")
        for relative, expected in metadata["member_hashes"].items():
            require(
                sha256_file(bundle / relative) == expected,
                f"raw member hash mismatch: {item['candidate_id']}/{relative}",
            )
        require(
            sha256_file(bundle / "HASHES.sha256") == metadata["hashes_sha256"],
            f"HASHES.sha256 mismatch: {item['candidate_id']}",
        )
        require(
            hash_uncompressed_gzip(bundle / "repo" / "tree.tar.gz")
            == metadata["repo_tar_uncompressed_sha256"],
            f"uncompressed repository tar hash mismatch: {item['candidate_id']}",
        )
        aggregate_rows.append(
            f"{item['candidate_id']}\t{metadata['bundle_manifest_sha256']}\n"
        )
    return sha256_bytes("".join(aggregate_rows).encode("utf-8"))


def write_revised_audits(
    trace_audit: dict[str, Any],
    original_audit: dict[str, Any],
    aggregate: str,
) -> None:
    trace_json = DATASET / "FIRST-SURVIVOR-TRACE-AUDIT.json"
    write_json(trace_json, trace_audit)
    trace_lines = [
        "# Dataset A First-Survivor Trace Audit",
        "",
        "```text",
        "status                              : FIRST_SURVIVOR_TRACE_AUDIT_PASS",
        f"source traces verified              : {trace_audit['source_traces_verified']}/108",
        f"eligible first-survivor traces       : {trace_audit['eligible_first_survivor_traces_verified']}/100",
        f"NO_CANDIDATE full A+B traces          : {trace_audit['no_candidate_full_traces_verified']}/8",
        f"total inspected trace entries         : {trace_audit['total_trace_entries_verified']}",
        "first-survivor trace verification   : PASS",
        "semantic contents interpreted       : NO",
        "```",
        "",
        "For every source, the verifier hash-checked `open-issue-metadata.json.gz`",
        "and `screen-trace.json.gz`, independently rebuilt the frozen A then B",
        "sequence, and matched every inspected trace prefix entry by position,",
        "partition, issue number, and creation time. It independently recomputed",
        "the frozen JUNK predicate from titles.",
        "",
        "For each eligible source, the first and only `SURVIVES_ALL_SCREENS` entry",
        "is the final inspected trace entry and matches the chosen manifest issue.",
        "For each NO_CANDIDATE source, the trace covers the complete A+B sequence",
        "and contains no survivor.",
        "",
        "| source | result | A | B | inspected | verification |",
        "|---:|---|---:|---:|---:|---|",
    ]
    for item in trace_audit["records"]:
        trace_lines.append(
            f"| {item['candidate_id']} | {item['result']} | {item['a_count']} | {item['b_count']} | {item['trace_entry_count']} | {item['verification']} |"
        )
    write_text(DATASET / "FIRST-SURVIVOR-TRACE-AUDIT.md", "\n".join(trace_lines))

    revised_checks = dict(original_audit["checks"])
    revised_checks["first_issue_surviving_all_screens"] = True
    revised_checks.update(
        {
            "108_source_trace_hash_pairs_verified": True,
            "a_b_sequence_reconstructed_from_frozen_metadata": True,
            "eligible_first_and_unique_survivor_verified": True,
            "no_candidate_full_a_b_trace_verified": True,
            "junk_predicate_independently_recomputed": True,
            "selection_unchanged_from_original_freeze": True,
            "capture_aggregate_unchanged_from_original_freeze": aggregate
            == original_audit["raw_capture_aggregate_sha256"],
        }
    )
    require(all(value is True for value in revised_checks.values()), "revised audit check failed")
    revised = {
        "schema_version": 2,
        "status": "SELECTION_AUDIT_REVISED_FIRST_SURVIVOR_TRACE_VERIFIED",
        "supersedes_for_first_survivor_check": "SELECTION-AUDIT.json",
        "original_selection_audit_sha256": sha256_file(DATASET / "SELECTION-AUDIT.json"),
        "first_survivor_trace_audit_sha256": sha256_file(trace_json),
        "checks": revised_checks,
        "source_traces_verified": 108,
        "eligible_count": 100,
        "no_candidate_count": 8,
        "selected_count": 90,
        "raw_capture_aggregate_sha256": aggregate,
        "selection_changed": False,
        "capture_hashes_changed": False,
        "github_api_access": "NOT_PERFORMED",
        "enumeration_rerun": "NOT_PERFORMED",
        "capture_rerun": "NOT_PERFORMED",
        "semantic_contents_interpreted": "NO",
    }
    write_json(DATASET / "SELECTION-AUDIT-REVISED.json", revised)
    revised_lines = [
        "# Dataset A Selection Audit — Revised",
        "",
        "```text",
        "status                    : SELECTION_AUDIT_REVISED_FIRST_SURVIVOR_TRACE_VERIFIED",
        "108/108 source traces     : VERIFIED",
        "100 ELIGIBLE              : VERIFIED",
        "8 NO_CANDIDATE            : VERIFIED",
        "90 selected               : UNCHANGED / VERIFIED",
        "first-survivor trace      : PASS",
        "capture hashes            : UNCHANGED",
        "GitHub API / rerun        : NOT PERFORMED",
        "semantic interpretation   : NO",
        "```",
        "",
        "The original audit's `scan_position >= 1` check was insufficient and is",
        "superseded for the first-survivor property by the frozen-mechanics trace",
        "verification in `FIRST-SURVIVOR-TRACE-AUDIT`.",
        "",
        "| check | result |",
        "|---|---|",
    ]
    for name, result in revised_checks.items():
        revised_lines.append(f"| {name} | {'PASS' if result else 'FAIL'} |")
    write_text(DATASET / "SELECTION-AUDIT-REVISED.md", "\n".join(revised_lines))


def verify(capture_root: Path, write_revised: bool = False) -> None:
    require(
        sha256_file(STUDY / "DATASET-A-PROTOCOL.md") == PROTOCOL_SHA256,
        "protocol SHA-256 mismatch",
    )
    identity_path = STUDY / "SOURCE-IDENTITY-AUDIT.json"
    require(
        sha256_file(identity_path) == IDENTITY_AUDIT_SHA256,
        "source identity audit SHA-256 mismatch",
    )
    identities = load_json(identity_path)["proposed"]
    candidates = load_json(DATASET / "CANDIDATE-MANIFEST.json")
    captures = load_json(DATASET / "CAPTURE-MANIFEST.json")
    selection = load_json(DATASET / "SELECTION.json")
    audit = load_json(DATASET / "SELECTION-AUDIT.json")

    records = candidates["records"]
    require(len(identities) == len(records) == 108, "source count is not 108")
    for index, (identity, record) in enumerate(zip(identities, records), 1):
        require(record["source_order"] == index, f"source order mismatch: {index}")
        require(
            record["repository_id"] == int(identity["repository_id"]),
            f"repository ID mismatch: {index}",
        )
        require(record["domain"] == identity["domain"], f"domain mismatch: {index}")
        require(
            record["order_within_domain"] == identity["order_within_domain"],
            f"within-domain order mismatch: {index}",
        )

    eligible = [item for item in records if item["result"] == "ELIGIBLE"]
    no_candidate = [item for item in records if item["result"] == "NO_CANDIDATE"]
    require(len(eligible) == 100, "eligible count is not 100")
    require(len(no_candidate) == 8, "NO_CANDIDATE count is not 8")
    require(len(captures["records"]) == 100, "capture manifest count is not 100")
    require(
        [item["candidate_id"] for item in captures["records"]]
        == [item["candidate_id"] for item in eligible],
        "capture manifest is not the exact eligible sequence",
    )

    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    domain_order: list[str] = []
    for item in records:
        if item["domain"] not in domain_order:
            domain_order.append(item["domain"])
        if item["result"] == "ELIGIBLE":
            by_domain[item["domain"]].append(item)
    expected = [
        item["candidate_id"]
        for domain in domain_order
        for item in by_domain[domain][:10]
    ]
    actual = [item["candidate_id"] for item in selection["selected"]]
    require(selection["terminal"] == "DATASET_A_SELECTION_COMPLETE", "wrong terminal")
    require(len(actual) == 90, "selected count is not 90")
    require(actual == expected, "selection is not first 10 eligible per domain")
    require(all(len(by_domain[domain]) >= 10 for domain in domain_order), "domain quota failed")
    require(all(value is True for value in audit["checks"].values()), "audit check failed")

    trace_audit = verify_first_survivor_traces(candidates, capture_root)

    aggregate = verify_raw_captures(candidates, capture_root)
    require(
        aggregate == audit["raw_capture_aggregate_sha256"],
        "raw capture aggregate hash mismatch",
    )
    verify_record_hashes()
    if write_revised:
        write_revised_audits(trace_audit, audit, aggregate)
    print("verification=PASS")
    print("sources=108")
    print("eligible=100")
    print("no_candidate=8")
    print("selected=90")
    print("source_traces_verified=108")
    print("first_survivor_trace_verification=PASS")
    print(f"raw_capture_aggregate_sha256={aggregate}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture-root", type=Path, default=DEFAULT_CAPTURE_ROOT)
    parser.add_argument("--write-revised-audit", action="store_true")
    args = parser.parse_args()
    verify(args.capture_root.resolve(), write_revised=args.write_revised_audit)


if __name__ == "__main__":
    main()
