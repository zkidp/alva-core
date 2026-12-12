#!/usr/bin/env python3
"""Independent verifier for the frozen transformability prefilter.

Re-derives everything from the COMMITTED final gold (git show HEAD:path),
independent of the generator's output:
  - 186/186 workload identities and fates (class + valid_obligation_count)
  - PREFILTER-RECORDS == PREFILTER-MANIFEST.records
  - PREFILTER-MANIFEST.candidates == exactly the candidate records
  - per candidate: class == B, count == 1, one valid id, exactly one
    validity=YES obligation, valid id == YES obligation id
  - per workload: prefilter candidate_id == final gold candidate_id and
    prefilter domain == final gold domain (metadata cannot drift)
  - O_STAR_SIGNATURE (7 frozen fields) recomputed and content_sha256
    re-derived == frozen value
  - candidate count 66; per-domain 13/9/8/8/7/6/6/5/4; fates 116/4/66
  - PREFILTER-MANIFEST.candidates == EXACT ordered candidate records
    (order is part of downstream first-4-per-domain selection provenance)
  - PREFILTER-MANIFEST top-level fields (n, candidate_count, fate_counts,
    per_domain_candidates, status, authorization, source) == frozen values
  - source FINAL-GOLD-MANIFEST committed == E8C4EDAB...
  - PREFILTER artifact committed hashes == frozen (from freeze record)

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
OUT = GOLD.parent / "transformability-prefilter"

SOURCE_MANIFEST_COMMITTED = "E8C4EDAB46871CE6778DE594D0FA38157658C2C198EA151945CEB056822CD2BC"

# Committed-bytes (LF canonical) identities of the frozen prefilter artifacts,
# as pinned in TRANSFORMABILITY-PREFILTER-FREEZE.md.
EXPECTED_ARTIFACT_COMMITTED = {
    "PREFILTER-RECORDS.json": "10CCBA46939766AE3A89CD4F68AA479A5EA18C5C8A0685CEBE0A213EC6852CA0",
    "PREFILTER-MANIFEST.json": "087558AF4F836DAB6AA26E83BE5A4CD1DB78E8C4D797ACCA9A24F7B3B2BE964B",
    "PREFILTER-AUDIT.json": "9D830C785A6DA580AEB0E934DE6CA944FBD2CB1E17827FE49F5B2D57696470BC",
    # Documentation artifact; text corrected on 2026-08-25 to the canonical
    # 7-field O* signature definition (no semantic data changed).
    "PREFILTER-REPORT.md": "B613549DAA43A6321E04A76D0AFA7E78821153A3D3F471E650B401CECA3CBEA9",
}

EXPECTED_MANIFEST_METADATA = {
    "n": 186,
    "candidate_count": 66,
    "fate_counts": {
        "MULTIPLE_VALID_OBLIGATIONS": 4,
        "NOT_GOLD_B": 116,
        "TRANSFORMABILITY_CANDIDATE": 66,
    },
    "per_domain_candidates": {
        "API/error semantics": 6,
        "build/tooling": 8,
        "configuration": 4,
        "data-structure/algorithm": 5,
        "date-time": 8,
        "other": 7,
        "security/privacy": 6,
        "serialization/parsing": 13,
        "validation": 9,
    },
    "status": "DATASET_B_TRANSFORMABILITY_PREFILTER_COMPLETE",
    "authorization": "DATASET_B_TRANSFORMABILITY_PREFILTER_AUTHORIZED",
    "source": "B-ORIGINAL-FINAL-GOLD (dataset-b/gold/final/)",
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


def obligation_signature(obligation: dict) -> dict:
    """Frozen O_STAR_SIGNATURE (7 fields) — must match the documented
    definition in TRANSFORMABILITY-PREFILTER-FREEZE.md."""
    return {
        "obligation_id": obligation.get("obligation_id") or obligation.get("id"),
        "evidence_spans": obligation.get("evidence_spans", []),
        "proposition": obligation.get("proposition", ""),
        "modality": obligation.get("modality", ""),
        "validity": obligation.get("validity", ""),
        "validity_rule_trace": obligation.get("validity_rule_trace", []),
        "alternative_solution_note": obligation.get("alternative_solution_note", ""),
    }


def content_sha256(sig: dict) -> str:
    return sha256_bytes(
        json.dumps(sig, ensure_ascii=False, sort_keys=True).encode("utf-8")
    )


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    src_manifest = load_committed(FINAL / "FINAL-GOLD-MANIFEST.json")
    require(
        committed_sha(FINAL / "FINAL-GOLD-MANIFEST.json").upper()
        == SOURCE_MANIFEST_COMMITTED,
        "source final-gold manifest committed identity mismatch",
    )

    prefilter_records = load_committed(OUT / "PREFILTER-RECORDS.json")
    prefilter_manifest = load_committed(OUT / "PREFILTER-MANIFEST.json")

    require(len(prefilter_records) == 186, "prefilter records != 186")
    require(
        prefilter_records == prefilter_manifest["records"],
        "PREFILTER-RECORDS != manifest.records",
    )
    require(
        [r["workload_id"] for r in prefilter_records]
        == [e["workload_id"] for e in src_manifest["records"]],
        "prefilter workload id order != final gold manifest order",
    )

    fates: Counter[str] = Counter()
    domain_candidates: dict[str, int] = defaultdict(int)
    recomputed_candidates: list[dict] = []
    for entry in src_manifest["records"]:
        wid = entry["workload_id"]
        rec = load_committed(FINAL / "workloads" / f"{wid}.json")
        cls = rec["class"]
        count = rec["valid_obligation_count"]
        ids = rec["valid_obligation_ids"]
        if cls != "B":
            fate = "NOT_GOLD_B"
        elif count != 1:
            fate = "MULTIPLE_VALID_OBLIGATIONS"
        else:
            fate = "TRANSFORMABILITY_CANDIDATE"
        fates[fate] += 1

        pref = next(r for r in prefilter_records if r["workload_id"] == wid)
        require(
            pref["fate"] == fate
            and pref["class"] == cls
            and pref["valid_obligation_count"] == count
            and pref["candidate_id"] == rec["candidate_id"]
            and pref["domain"] == rec["domain"],
            f"fate/metadata mismatch: {wid}",
        )
        if fate == "TRANSFORMABILITY_CANDIDATE":
            require(cls == "B" and count == 1, f"candidate invariants: {wid}")
            require(len(ids) == 1, f"candidate valid ids: {wid}")
            yes_obligations = [
                o for o in rec["candidate_obligations"] if o.get("validity") == "YES"
            ]
            require(len(yes_obligations) == 1, f"candidate YES obligations: {wid}")
            o = yes_obligations[0]
            require(
                (o.get("obligation_id") or o.get("id")) == ids[0],
                f"valid id != YES obligation id: {wid}",
            )
            sig = obligation_signature(o)
            recomputed_hash = content_sha256(sig)
            frozen = pref["o_star"]
            require(
                frozen["obligation_id"] == sig["obligation_id"],
                f"O* obligation_id mismatch: {wid}",
            )
            require(
                frozen["content_sha256"].lower() == recomputed_hash.lower(),
                f"O* content_sha256 mismatch: {wid}",
            )
            require(
                frozen["evidence_spans"] == sig["evidence_spans"]
                and frozen["proposition"] == sig["proposition"]
                and frozen["modality"] == sig["modality"],
                f"O* content mismatch: {wid}",
            )
            domain_candidates[rec["domain"]] += 1
            recomputed_candidates.append(
                {"workload_id": wid, "domain": rec["domain"]}
            )

    require(dict(sorted(fates.items())) == {"NOT_GOLD_B": 116, "MULTIPLE_VALID_OBLIGATIONS": 4, "TRANSFORMABILITY_CANDIDATE": 66}, "fate counts mismatch")
    require(sum(fates.values()) == 186, "fates sum")
    require(len(recomputed_candidates) == 66, "candidate count != 66")
    require(
        dict(sorted(domain_candidates.items()))
        == EXPECTED_MANIFEST_METADATA["per_domain_candidates"],
        "per-domain candidate mismatch",
    )

    # Top-level manifest metadata must match frozen expected values.
    require(
        prefilter_manifest["n"] == EXPECTED_MANIFEST_METADATA["n"],
        "manifest.n mismatch",
    )
    require(
        prefilter_manifest["candidate_count"] == EXPECTED_MANIFEST_METADATA["candidate_count"],
        "manifest.candidate_count mismatch",
    )
    require(
        prefilter_manifest["fate_counts"] == EXPECTED_MANIFEST_METADATA["fate_counts"],
        "manifest.fate_counts mismatch",
    )
    require(
        prefilter_manifest["per_domain_candidates"]
        == EXPECTED_MANIFEST_METADATA["per_domain_candidates"],
        "manifest.per_domain_candidates mismatch",
    )
    require(
        prefilter_manifest["status"] == EXPECTED_MANIFEST_METADATA["status"]
        and prefilter_manifest["authorization"]
        == EXPECTED_MANIFEST_METADATA["authorization"]
        and prefilter_manifest["source"] == EXPECTED_MANIFEST_METADATA["source"],
        "manifest status/authorization/source mismatch",
    )

    # EXACT ordered equality: candidate order is part of the frozen
    # deterministic selection provenance (first 4 valid triplets/domain in
    # frozen source order). A reordering must fail verification.
    require(
        prefilter_manifest["candidates"]
        == [
            {
                "workload_id": r["workload_id"],
                "domain": r["domain"],
                "o_star": r["o_star"],
            }
            for r in prefilter_records
            if r["fate"] == "TRANSFORMABILITY_CANDIDATE"
        ],
        "manifest.candidates != EXACT ordered candidate records",
    )

    # Artifact committed identities (must match the freeze record pins)
    artifact_shas = {
        name: committed_sha(OUT / name)
        for name in (
            "PREFILTER-RECORDS.json",
            "PREFILTER-MANIFEST.json",
            "PREFILTER-AUDIT.json",
            "PREFILTER-REPORT.md",
        )
    }
    for name, sha in artifact_shas.items():
        require(
            sha.upper() == EXPECTED_ARTIFACT_COMMITTED[name],
            f"artifact committed identity mismatch: {name}",
        )
        print(f"committed {name}: {sha.upper()}")

    print("verify_transformability_prefilter=PASS")
    print("records=186")
    print("fates=" + json.dumps(dict(sorted(fates.items()))))
    print("per_domain_candidates=" + json.dumps(dict(sorted(domain_candidates.items()))))
    print(f"candidate_count={len(recomputed_candidates)}")


if __name__ == "__main__":
    sys.exit(main())
