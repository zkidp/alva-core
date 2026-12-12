#!/usr/bin/env python3
"""Independent verifier for the revised (descriptive-erratum) title-license
artifacts.

Re-derives the revision from COMMITTED sources:
  - original TITLE-LICENSE-DECISIONS.json / RECORDS.json / MANIFEST.json
  - the protocol-owner resolution (B176, B183 flip with fixed rationales)
and checks that the REVISED artifacts are exactly the original set with ONLY
those two decisions changed:
  - all 64 non-flipped decisions (decision AND rationale) byte-identical
  - all non-flipped record fields byte-identical
  - counts 15/51; validation survivors 7; other domains unchanged
  - revised manifest pins (original hashes, resolution sha, revised hashes)
  - artifact committed hashes == freeze pins

All identities are committed-bytes (LF) based; machine-independent.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]
REPO = GOLD.parents[2]
OUT = GOLD.parent / "title-license"

FLIPS = {
    "B176": (
        "TITLE_DOES_NOT_LICENSE_O",
        "Corrected per protocol-owner ruling "
        "(TITLE_LICENSE_DESCRIPTIVE_ERRATUM_RESOLUTION_AUTHORIZED): "
        "'a maintained version' does not entail the frozen O*'s "
        "'latest stable release'; the title alone does not assert the same "
        "target-state commitment.",
    ),
    "B183": (
        "TITLE_DOES_NOT_LICENSE_O",
        "Corrected per protocol-owner ruling "
        "(TITLE_LICENSE_DESCRIPTIVE_ERRATUM_RESOLUTION_AUTHORIZED): "
        "'Fix new errorprone warnings' does not license the frozen O* "
        "component 'pull in errorprone 2.4.0 locally'; the title alone does "
        "not assert the same target-state commitment.",
    ),
}

RESOLUTION_SHA256 = "011EA939FD7ABFB404955FB2F98902E0FF61382152453EC6E5C00B66E4B0D4C4"

EXPECTED_ARTIFACT_COMMITTED = {
    "TITLE-LICENSE-ERRATUM-RESOLUTION.md": "011EA939FD7ABFB404955FB2F98902E0FF61382152453EC6E5C00B66E4B0D4C4",
    "TITLE-LICENSE-DECISIONS-REVISED.json": "292D72EC004013279320F5A35A84D4F9B02106CCC265DE4AEF23B629B73B2FFB",
    "TITLE-LICENSE-RECORDS-REVISED.json": "BD5F6C77A7BB217EE426244A8C2513DD019CC3B3352E6DC7C2D04C724BD80952",
    "TITLE-LICENSE-REPORT-REVISED.md": "560AA4996AF5F7523BFE1B8C7CB674187A3DB2F2A08A161B2100F016A5CE484A",
    "TITLE-LICENSE-MANIFEST-REVISED.json": "4E03B07E6B25F4925EFA63014B62DF58845D330A5B1665972D88C6A8D67427A2",
}


def committed_bytes(rel: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
        check=True,
    ).stdout


def rel(path: Path) -> str:
    return str(path.relative_to(REPO)).replace("\\", "/")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def committed_sha(path: Path) -> str:
    return sha256_bytes(committed_bytes(rel(path)))


def load_committed(path: Path):
    return json.loads(committed_bytes(rel(path)).decode("utf-8"))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> int:
    orig_decisions = load_committed(OUT / "TITLE-LICENSE-DECISIONS.json")["decisions"]
    orig_records = load_committed(OUT / "TITLE-LICENSE-RECORDS.json")

    rev_decisions_pkg = load_committed(OUT / "TITLE-LICENSE-DECISIONS-REVISED.json")
    rev_decisions = rev_decisions_pkg["decisions"]
    require(set(rev_decisions.keys()) == set(orig_decisions.keys()), "decision id set changed")
    for wid, d in orig_decisions.items():
        if wid in FLIPS:
            continue
        require(
            rev_decisions[wid] == {"decision": d["decision"], "rationale": d["rationale"]},
            f"non-flipped decision drifted: {wid}",
        )
    for wid in FLIPS:
        require(
            rev_decisions[wid]["decision"] == FLIPS[wid][0]
            and rev_decisions[wid]["rationale"] == FLIPS[wid][1],
            f"flip not applied exactly: {wid}",
        )

    rev_records = load_committed(OUT / "TITLE-LICENSE-RECORDS-REVISED.json")
    require(len(rev_records) == 66, "revised records != 66")
    for orig in orig_records:
        nr = next(r for r in rev_records if r["workload_id"] == orig["workload_id"])
        if orig["workload_id"] in FLIPS:
            expected = dict(orig)
            expected["title_license_decision"] = FLIPS[orig["workload_id"]][0]
            expected["rationale"] = FLIPS[orig["workload_id"]][1]
            require(nr == expected, f"flipped record drift: {orig['workload_id']}")
        else:
            require(nr == orig, f"non-flipped record drift: {orig['workload_id']}")

    counts = Counter(r["title_license_decision"] for r in rev_records)
    require(
        dict(sorted(counts.items()))
        == {"TITLE_DOES_NOT_LICENSE_O": 51, "TITLE_LICENSES_O": 15},
        "revised counts != 15/51",
    )
    survivors = defaultdict(int)
    for r in rev_records:
        if r["title_license_decision"] == "TITLE_DOES_NOT_LICENSE_O":
            survivors[r["domain"]] += 1
    expect = {
        "API/error semantics": 4,
        "build/tooling": 7,
        "configuration": 1,
        "data-structure/algorithm": 3,
        "date-time": 7,
        "other": 4,
        "security/privacy": 5,
        "serialization/parsing": 13,
        "validation": 7,
    }
    require(dict(sorted(survivors.items())) == expect, "revised survivors mismatch")

    manifest = load_committed(OUT / "TITLE-LICENSE-MANIFEST-REVISED.json")
    require(manifest["records"] == rev_records, "revised manifest.records mismatch")
    require(
        manifest["decision_counts"] == dict(sorted(counts.items())),
        "revised manifest decision_counts mismatch",
    )
    require(
        manifest["original_records_sha256"].lower()
        == committed_sha(OUT / "TITLE-LICENSE-RECORDS.json").lower(),
        "original records pin mismatch",
    )
    require(
        manifest["original_decisions_sha256"].lower()
        == committed_sha(OUT / "TITLE-LICENSE-DECISIONS.json").lower(),
        "original decisions pin mismatch",
    )
    require(
        manifest["resolution_sha256"].lower() == RESOLUTION_SHA256.lower(),
        "resolution pin mismatch",
    )
    require(
        manifest["records_sha256"].lower()
        == committed_sha(OUT / "TITLE-LICENSE-RECORDS-REVISED.json").lower(),
        "revised records pin mismatch",
    )
    require(
        manifest["decisions_sha256"].lower()
        == committed_sha(OUT / "TITLE-LICENSE-DECISIONS-REVISED.json").lower(),
        "revised decisions pin mismatch",
    )

    for name, expected in EXPECTED_ARTIFACT_COMMITTED.items():
        sha = committed_sha(OUT / name)
        require(sha.upper() == expected, f"artifact committed identity mismatch: {name}")
        print(f"committed {name}: {sha.upper()}")

    print("verify_title_license_revised=PASS")
    print("records=66")
    print("decision_counts=" + json.dumps(dict(sorted(counts.items()))))
    print("validation_survivors=" + str(expect["validation"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
