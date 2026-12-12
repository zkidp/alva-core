#!/usr/bin/env python3
"""Independent verifier for the TITLE-LICENSES-O adjudication stage.

Re-derives everything from COMMITTED sources (git show HEAD:...):
  - prefilter candidates (66, frozen order) + their frozen O* pins
  - B-ORIGINAL-INPUT-MANIFEST authoritative title (+ title_sha256)
  - final gold workload records (candidate_id / domain / title sha)
and checks that the TITLE-LICENSE-INPUT / DECISIONS / RECORDS / MANIFEST
artifacts are exact, ordered, and internally consistent:
  - input records == recomputed package (workload order, candidate_id,
    domain, title, title sha, o_star pins)
  - decisions cover exactly 66; decisions are valid
  - records == input merged with decisions (field-by-field)
  - manifest.records == records; counts / per-domain recomputed
  - manifest-pinned input/decisions/records hashes == committed hashes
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
FINAL = GOLD / "final"
OUT = GOLD.parent / "title-license"

SOURCE_PINS = {
    "B-ORIGINAL-INPUT-MANIFEST.json": "B80054FFA74EABF706B9E9C3D0D3E1C83663F16B814F1FB250E0BAAC830830BF",
    "FINAL-GOLD-MANIFEST.json": "E8C4EDAB46871CE6778DE594D0FA38157658C2C198EA151945CEB056822CD2BC",
    "PREFILTER-MANIFEST.json": "087558AF4F836DAB6AA26E83BE5A4CD1DB78E8C4D797ACCA9A24F7B3B2BE964B",
}

EXPECTED_ARTIFACT_COMMITTED = {
    "TITLE-LICENSE-INPUT.json": "C724A1975778932B6116851E71C7B0CC45B0972B2B8F13AF5F1FE3441921EC9F",
    "TITLE-LICENSE-DECISIONS.json": "EFE328F189C73830B13D90923C19FBA49BF8731FAE95E8A6BAA6931BEB4EB6D7",
    "TITLE-LICENSE-RECORDS.json": "0BE9A77BF547A187A9C5A7C1DA2EA513DFF0E48C6812F2AD72F527D4AC06A43F",
    "TITLE-LICENSE-MANIFEST.json": "2AE362053FB52CC951D2EA31B1C67B30AE9AD308546E6EB6FDD0048693020EC7",
    "TITLE-LICENSE-AUDIT.json": "5221846777EE20D2AFF4FB48BF72179DB0DADFA0A461A57AE82ED4AA572BB469",
    "TITLE-LICENSE-REPORT.md": "3E90C01A977C4BE70A046153563F57D12599FC71F1B58C7E71FD88DD01D6C839",
}

ALLOWED_DECISIONS = {"TITLE_LICENSES_O", "TITLE_DOES_NOT_LICENSE_O"}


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
    # Source pins
    for name, expected in SOURCE_PINS.items():
        if name == "FINAL-GOLD-MANIFEST.json":
            path = FINAL / name
        elif name == "PREFILTER-MANIFEST.json":
            path = OUT.parent / "transformability-prefilter" / name
        else:
            path = GOLD / name
        require(
            committed_sha(path).upper() == expected,
            f"source committed identity mismatch: {name}",
        )

    prefilter = load_committed(
        OUT.parent / "transformability-prefilter" / "PREFILTER-MANIFEST.json"
    )
    input_manifest = load_committed(GOLD / "B-ORIGINAL-INPUT-MANIFEST.json")
    im_by_wid = {r["workload_id"]: r for r in input_manifest["records"]}

    # Recompute the expected input package from committed sources.
    expected_input = []
    for c in prefilter["candidates"]:
        wid = c["workload_id"]
        im = im_by_wid[wid]
        fg_rec = load_committed(FINAL / "workloads" / f"{wid}.json")
        title = im["authoritative_evidence"]["title"]
        title_sha = im["authoritative_evidence"]["title_sha256"]
        require(
            sha256_bytes(title.encode("utf-8")) == title_sha,
            f"{wid}: input title sha recompute",
        )
        require(
            fg_rec["authoritative_title_sha256"] == title_sha
            and fg_rec["candidate_id"] == im["candidate_id"],
            f"{wid}: final gold title/candidate cross-check",
        )
        expected_input.append(
            {
                "workload_id": wid,
                "candidate_id": fg_rec["candidate_id"],
                "domain": c["domain"],
                "authoritative_title": title,
                "authoritative_title_sha256": title_sha,
                "o_star": {
                    "obligation_id": c["o_star"]["obligation_id"],
                    "content_sha256": c["o_star"]["content_sha256"],
                    "proposition": c["o_star"]["proposition"],
                    "modality": c["o_star"]["modality"],
                },
            }
        )

    inp = load_committed(OUT / "TITLE-LICENSE-INPUT.json")
    require(inp["n"] == 66, "input n != 66")
    require(inp["records"] == expected_input, "input records != recomputed package")

    decisions = load_committed(OUT / "TITLE-LICENSE-DECISIONS.json")["decisions"]
    require(
        set(decisions.keys()) == {r["workload_id"] for r in expected_input},
        "decision coverage != 66 input workloads",
    )
    require(
        all(d["decision"] in ALLOWED_DECISIONS for d in decisions.values()),
        "invalid decision value",
    )

    expected_records = []
    for r in expected_input:
        d = decisions[r["workload_id"]]
        expected_records.append(
            {
                "workload_id": r["workload_id"],
                "candidate_id": r["candidate_id"],
                "domain": r["domain"],
                "authoritative_title": r["authoritative_title"],
                "authoritative_title_sha256": r["authoritative_title_sha256"],
                "o_star": r["o_star"],
                "title_license_decision": d["decision"],
                "rationale": d["rationale"],
            }
        )
    records = load_committed(OUT / "TITLE-LICENSE-RECORDS.json")
    require(len(records) == 66, "records != 66")
    require(records == expected_records, "records != recomputed merge")

    manifest = load_committed(OUT / "TITLE-LICENSE-MANIFEST.json")
    require(manifest["records"] == records, "manifest.records != records")
    counts = Counter(r["title_license_decision"] for r in records)
    require(
        manifest["decision_counts"] == dict(sorted(counts.items())),
        "manifest.decision_counts mismatch",
    )
    per_domain = defaultdict(int)
    for r in records:
        if r["title_license_decision"] == "TITLE_DOES_NOT_LICENSE_O":
            per_domain[r["domain"]] += 1
    expect_survivors = {
        "API/error semantics": 4,
        "build/tooling": 7,
        "configuration": 1,
        "data-structure/algorithm": 3,
        "date-time": 7,
        "other": 4,
        "security/privacy": 5,
        "serialization/parsing": 13,
        "validation": 5,
    }
    require(dict(sorted(per_domain.items())) == expect_survivors, "survivors mismatch")
    require(
        manifest["input_package_sha256"].lower()
        == committed_sha(OUT / "TITLE-LICENSE-INPUT.json").lower(),
        "manifest input hash mismatch",
    )
    require(
        manifest["decisions_sha256"].lower()
        == committed_sha(OUT / "TITLE-LICENSE-DECISIONS.json").lower(),
        "manifest decisions hash mismatch",
    )
    require(
        manifest["records_sha256"].lower()
        == committed_sha(OUT / "TITLE-LICENSE-RECORDS.json").lower(),
        "manifest records hash mismatch",
    )

    for name, expected in EXPECTED_ARTIFACT_COMMITTED.items():
        sha = committed_sha(OUT / name)
        require(sha.upper() == expected, f"artifact committed identity mismatch: {name}")
        print(f"committed {name}: {sha.upper()}")

    print("verify_title_license=PASS")
    print("records=66")
    print("decision_counts=" + json.dumps(dict(sorted(counts.items()))))
    print("survivors=" + json.dumps(dict(sorted(per_domain.items()))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
