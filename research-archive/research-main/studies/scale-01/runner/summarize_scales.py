"""Validate the complete zero-model cross-scale witness matrix."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re

from qualify_linux import SEAL


def summarize(args):
    if not re.fullmatch("[0-9a-f]{40}", args.core_revision):
        raise ValueError("Exact Core source commit required")
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SEAL:
        raise ValueError("Sealed archive changed")
    rows = [json.loads(line) for line in args.receipts.read_text(encoding="utf-8").splitlines() if line.strip()]
    expected = {(size, f"{category}{index:02}", arm) for size in ("S2", "S3", "S4")
                for category in "LXD" for index in range(1, 7) for arm in ("T0", "T1", "N")}
    if len(rows) != len(expected) or {(row["size"], row["task"], row["arm"]) for row in rows} != expected:
        raise ValueError("Incomplete or duplicate cross-scale witness matrix")
    results, revisions = [], {}
    for row in rows:
        prepared, published, evaluation = row["prepared"], row["published"], row["evaluation"]
        passed = (row["passed"] and prepared["status"] == "PREPARED"
                  and published.get("status") == "PUBLISHED"
                  and published.get("fresh_authority_matches") is True
                  and evaluation and evaluation["status"] == "PASS"
                  and all(evaluation["checks"][key] == prepared["checks"][key] == "PASS"
                          for key in ("check", "build", "test"))
                  and prepared["test_receipt"]["snapshot_sha256"] == evaluation["tested_snapshot_sha256"]
                  and published["commit"]["revision"] == evaluation["project_revision"])
        if bool(row["passed"]) != bool(passed):
            raise ValueError("Passing outcome has inconsistent validation evidence")
        key = row["size"], row["task"]
        if passed:
            revision = published["commit"]["revision"]
            if revisions.setdefault(key, revision) != revision:
                raise ValueError("Arms published different project revisions")
        results.append({"size": row["size"], "task": row["task"], "arm": row["arm"], "passed": bool(passed),
                        "published_revision": published.get("commit", {}).get("revision"),
                        "checks": evaluation.get("checks") if evaluation else None})
    task_passes = {task: all(row["passed"] for row in results if row["task"] == task)
                   for task in sorted({row["task"] for row in rows})}
    counts = collections.Counter(row["size"] for row in results if row["passed"])
    return {"core_revision": args.core_revision, "archive_sha256": SEAL,
            "compiler_sha256": hashlib.sha256(args.compiler.read_bytes()).hexdigest(),
            "raw_receipt_sha256": hashlib.sha256(args.receipts.read_bytes()).hexdigest(),
            "runs": 162, "passed": sum(bool(row["passed"]) for row in results), "model_calls": 0,
            "passed_by_size": dict(counts), "task_cross_scale_passes": task_passes, "witnesses": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("receipts", "compiler", "archive", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--core-revision", required=True)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(summarize(args), output, indent=2)
        output.write("\n")
