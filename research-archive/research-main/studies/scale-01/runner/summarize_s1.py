"""Validate both S1 receipt matrices and publish only outcomes and digests."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from qualify_linux import SEAL


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def matrix(path, dimension, labels):
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    expected = {(f"{category}{index:02}", label) for category in "LXD"
                for index in range(1, 7) for label in labels}
    if len(rows) != len(expected) or {(row["task"], row[dimension]) for row in rows} != expected:
        raise ValueError("Incomplete or duplicate receipt matrix")
    return rows


def summarize(args):
    if digest(args.archive) != SEAL or not re.fullmatch("[0-9a-f]{40}", args.core_revision):
        raise ValueError("Unexpected archive digest or compiler source revision")
    qualifications = matrix(args.qualification, "variant", ("base", "reference", "negative"))
    replays = matrix(args.replay, "arm", ("T0", "T1", "N"))
    for row in qualifications:
        receipt = row["receipt"]
        reference = row["variant"] == "reference"
        expected_exit = 0 if reference else 101
        expected_test = "test result: ok." if reference else "test result: FAILED."
        if not (row["passed"] and receipt["status"] == "EXECUTED" and receipt["exit"] == expected_exit
                and expected_test in receipt["stdout"]["text"]):
            raise ValueError(f"Qualification failed for {row['task']} {row['variant']}")
    witnesses = []
    revisions = {}
    for row in replays:
        prepared, published, evaluation = row["prepared"], row["published"], row["evaluation"]
        if not (row["passed"] and prepared["status"] == "PREPARED" and published["status"] == "PUBLISHED"
                and published["fresh_authority_matches"] is True and evaluation["status"] == "PASS"
                and prepared["test_receipt"]["snapshot_sha256"] == evaluation["tested_snapshot_sha256"]
                and published["commit"]["revision"] == evaluation["project_revision"]
                and all(prepared["checks"][check] == evaluation["checks"][check] == "PASS"
                        for check in ("check", "build", "test"))):
            raise ValueError(f"Replay failed for {row['task']} {row['arm']}")
        revision = published["commit"]["revision"]
        if revisions.setdefault(row["task"], revision) != revision:
            raise ValueError("Arms published different reference revisions")
        witnesses.append({"task": row["task"], "arm": row["arm"], "published_revision": revision})
    return {
        "size": "S1", "core_revision": args.core_revision, "compiler_sha256": digest(args.compiler),
        "archive_sha256": SEAL, "qualification_receipt_sha256": digest(args.qualification),
        "replay_receipt_sha256": digest(args.replay), "qualification_runs": 54, "qualification_passed": 54,
        "replay_runs": 54, "replay_passed": 54, "model_calls": 0, "witnesses": witnesses,
        "pending": ["S2-S4 qualification and replays"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "qualification", "replay", "compiler", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--core-revision", required=True)
    args = parser.parse_args()
    result = summarize(args)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
