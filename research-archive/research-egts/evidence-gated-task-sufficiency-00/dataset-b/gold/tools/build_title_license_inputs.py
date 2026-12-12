#!/usr/bin/env python3
"""Build the TITLE-LICENSES-O input package for the 66 frozen
TRANSFORMABILITY_CANDIDATE workloads.

Isolation rule (per TITLE_LICENSES_O_ADJUDICATION_AUTHORIZED):
  the adjudicator sees ONLY
    - workload_id / candidate_id / domain
    - authoritative title + its SHA-256
    - frozen O* obligation_id / content_sha256 / proposition / modality
  NOT the body, and NOT the O* body evidence spans.

Source order = frozen prefilter candidate order (PREFILTER-MANIFEST.candidates).
The title text is taken from the frozen B-ORIGINAL-INPUT-MANIFEST and its
title_sha256 is cross-checked against the committed final gold record's
authoritative_title_sha256.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]
REPO = GOLD.parents[2]
FINAL = GOLD / "final"
OUT = GOLD.parent / "title-license"


def committed_bytes(rel: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
        check=True,
    ).stdout


def rel(path: Path) -> str:
    return str(path.relative_to(REPO)).replace("\\", "/")


def load_committed(path: Path):
    return json.loads(committed_bytes(rel(path)).decode("utf-8"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")
    path.write_bytes(payload)


def main() -> int:
    prefilter = load_committed(OUT.parent / "transformability-prefilter" / "PREFILTER-MANIFEST.json")
    input_manifest = load_committed(GOLD / "B-ORIGINAL-INPUT-MANIFEST.json")
    final_manifest = load_committed(FINAL / "FINAL-GOLD-MANIFEST.json")

    if len(prefilter["candidates"]) != 66:
        raise RuntimeError("prefilter candidates != 66")

    by_wid = {r["workload_id"]: r for r in input_manifest["records"]}
    fg_by_wid = {r["workload_id"]: r for r in final_manifest["records"]}

    records = []
    for c in prefilter["candidates"]:
        wid = c["workload_id"]
        im = by_wid.get(wid)
        if im is None:
            raise RuntimeError(f"input manifest missing {wid}")
        fg = fg_by_wid.get(wid)
        if fg is None:
            raise RuntimeError(f"final gold manifest missing {wid}")
        fg_rec = load_committed(FINAL / "workloads" / f"{wid}.json")

        title = im["authoritative_evidence"]["title"]
        title_sha = im["authoritative_evidence"]["title_sha256"]
        computed = sha256_bytes(title.encode("utf-8"))
        if computed != title_sha:
            raise RuntimeError(f"{wid}: input title sha mismatch")
        if fg_rec["authoritative_title_sha256"] != title_sha:
            raise RuntimeError(f"{wid}: final gold title sha mismatch")
        if im["candidate_id"] != fg_rec["candidate_id"]:
            raise RuntimeError(f"{wid}: candidate_id mismatch input vs final gold")

        o = c["o_star"]
        records.append(
            {
                "workload_id": wid,
                "candidate_id": fg_rec["candidate_id"],
                "domain": c["domain"],
                "authoritative_title": title,
                "authoritative_title_sha256": title_sha,
                "o_star": {
                    "obligation_id": o["obligation_id"],
                    "content_sha256": o["content_sha256"],
                    "proposition": o["proposition"],
                    "modality": o["modality"],
                },
            }
        )

    package = {
        "schema_version": 1,
        "authorization": "TITLE_LICENSES_O_ADJUDICATION_AUTHORIZED",
        "source_prefilter": "dataset-b/transformability-prefilter/PREFILTER-MANIFEST.json (committed)",
        "source_input_manifest": "dataset-b/gold/B-ORIGINAL-INPUT-MANIFEST.json (committed)",
        "source_final_gold_manifest": "dataset-b/gold/final/FINAL-GOLD-MANIFEST.json (committed)",
        "n": 66,
        "isolation": "title + frozen O* identity/proposition/modality only; no body; no O* evidence spans",
        "records": records,
    }
    out_path = OUT / "TITLE-LICENSE-INPUT.json"
    write_json(out_path, package)
    print(f"title_license_inputs=COMPLETE n={len(records)}")
    print(f"input_sha256={sha256_bytes(out_path.read_bytes())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
