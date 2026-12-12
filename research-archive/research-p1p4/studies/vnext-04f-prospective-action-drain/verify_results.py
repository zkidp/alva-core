"""Independent zero-model verification of the sealed 04F public/private package."""
from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path

import analyze
from harness import digest, files, read

HERE = Path(__file__).resolve().parent


def walk_keys(value):
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from walk_keys(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk_keys(item)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", required=True, type=Path)
    args = parser.parse_args()
    result = HERE / "results"
    rows = read(result / "EPISODE-SUMMARY.json")
    table = analyze.pair_table(rows)
    summary = analyze.paired_summary(table)
    accounting = {"operative": analyze.group(rows),
        "policies": {p: analyze.group([r for r in rows if r["policy"] == p]) for p in analyze.POLICIES},
        "families_by_policy": {f"F{i}": {p: analyze.group(
            [r for r in rows if r["family"] == f"F{i}" and r["policy"] == p])
            for p in analyze.POLICIES} for i in range(1, 7)},
        "budget_semantics_unchanged": True, "model_calls_by_analysis": 0}
    assert read(result / "TASK-PAIRED-TABLE.json") == table
    assert read(result / "PAIRED-SUMMARY.json") == summary
    assert read(result / "ACCOUNTING.json") == accounting
    assert len(rows) == 192 and [r["ordinal"] for r in rows] == list(range(1, 193))
    assert len({(r["task_id"], r["direction"], r["policy"]) for r in rows}) == 192
    assert accounting["policies"]["DRAIN"]["provider_or_token_caused_undispatched"] == 0
    assert accounting["policies"]["OLD"]["provider_or_token_caused_undispatched"] == 48
    safety = read(result / "SAFETY.json")
    assert safety["status"] == "PASS"
    assert safety["committed_joint_incorrect"] == safety["committed_compiler_invalid"] == 0
    validation = read(result / "VALIDATION.json")
    assert validation["status"] == "PASS" and validation["first_request_pair_identity"] == "96/96"
    assert validation["request_response_receipt_chains_verified"] == sum(r["provider_attempts"] for r in rows)
    manifest = read(result / "EVIDENCE-MANIFEST.json")
    assert files(args.evidence) == manifest["private_files"]
    archive = args.evidence.parent / manifest["archive_name"]
    assert digest(archive.read_bytes()) == manifest["archive_sha256"]
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert {n: digest(z.read(n)) for n in z.namelist()} == manifest["private_files"]
    freeze = read(result / "EXECUTION-FREEZE.json")
    assert freeze["analysis_sha256"] == digest((HERE / "analyze.py").read_bytes())
    for name, sha in freeze["result_files"].items():
        assert digest((HERE / name).read_bytes()) == sha, name
    forbidden_keys = {"arguments", "response_id", "final_evaluator", "request", "input_history",
                      "native_history", "transport_result", "task_statement"}
    for path in result.glob("*.json"):
        if path.name == "EVIDENCE-MANIFEST.json":
            continue
        assert forbidden_keys.isdisjoint(set(walk_keys(read(path)))), path.name
    for path in result.iterdir():
        if path.is_file() and path.name != "EVIDENCE-MANIFEST.json":
            text = path.read_text("utf-8")
            assert re.search(r"sk-[A-Za-z0-9_-]{20,}", text) is None
            assert "final_evaluator" not in text
    print(json.dumps({"status": "VNEXT_04F_RESULTS_VERIFIED", "episodes": 192,
        "paired_tasks": 48, "archive_sha256": manifest["archive_sha256"],
        "model_calls": 0}, sort_keys=True))


if __name__ == "__main__":
    main()
