#!/usr/bin/env python3
"""Apply the narrow TITLE_LICENSE_DESCRIPTIVE_ERRATUM_RESOLUTION_AUTHORIZED
correction (B176, B183: TITLE_LICENSES_O -> TITLE_DOES_NOT_LICENSE_O).

Mechanical only: reads the COMMITTED original decisions/records, flips exactly
those two decisions (and their rationales), and emits revised artifacts. All
other 64 decisions/rationales and all other record fields are preserved
byte-for-byte. Original frozen artifacts are never modified.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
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


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((text.rstrip() + "\n").encode("utf-8"))


def main() -> int:
    orig_decisions = load_committed(OUT / "TITLE-LICENSE-DECISIONS.json")["decisions"]
    orig_records = load_committed(OUT / "TITLE-LICENSE-RECORDS.json")
    orig_manifest = load_committed(OUT / "TITLE-LICENSE-MANIFEST.json")

    if len(orig_records) != 66 or set(FLIPS) != {"B176", "B183"}:
        raise RuntimeError("unexpected source size/flip set")
    if any(orig_decisions[w]["decision"] != "TITLE_LICENSES_O" for w in FLIPS):
        raise RuntimeError("original decisions not TITLE_LICENSES_O for flips")

    revised_decisions = {
        wid: (
            {"decision": d["decision"], "rationale": d["rationale"]}
            if wid not in FLIPS
            else {"decision": FLIPS[wid][0], "rationale": FLIPS[wid][1]}
        )
        for wid, d in orig_decisions.items()
    }
    # Preserve the original decision-schema ordering.
    decisions_src = load_committed(OUT / "TITLE-LICENSE-DECISIONS.json")
    revised_decisions_pkg = {
        "schema_version": decisions_src.get("schema_version", 1),
        "adjudicator": decisions_src.get("adjudicator", "executor-title-license-01"),
        "authorization": "TITLE_LICENSE_DESCRIPTIVE_ERRATUM_RESOLUTION_AUTHORIZED",
        "isolation_attestation": decisions_src.get("isolation_attestation", ""),
        "criterion": decisions_src.get("criterion", ""),
        "decisions": revised_decisions,
    }

    revised_records = []
    for r in orig_records:
        nr = dict(r)
        if r["workload_id"] in FLIPS:
            nr["title_license_decision"] = FLIPS[r["workload_id"]][0]
            nr["rationale"] = FLIPS[r["workload_id"]][1]
        revised_records.append(nr)

    counts = Counter(r["title_license_decision"] for r in revised_records)
    per_domain = defaultdict(
        lambda: {"total": 0, "TITLE_LICENSES_O": 0, "TITLE_DOES_NOT_LICENSE_O": 0}
    )
    for r in revised_records:
        per_domain[r["domain"]]["total"] += 1
        per_domain[r["domain"]][r["title_license_decision"]] += 1
    per_domain_out = {k: dict(v) for k, v in sorted(per_domain.items())}

    decisions_path = OUT / "TITLE-LICENSE-DECISIONS-REVISED.json"
    records_path = OUT / "TITLE-LICENSE-RECORDS-REVISED.json"
    write_json(decisions_path, revised_decisions_pkg)
    write_json(records_path, revised_records)

    manifest = {
        "schema_version": 1,
        "authorization": "TITLE_LICENSE_DESCRIPTIVE_ERRATUM_RESOLUTION_AUTHORIZED",
        "status": "TITLE_LICENSE_DESCRIPTIVE_REVISION_COMPLETE",
        "n": 66,
        "decision_counts": dict(sorted(counts.items())),
        "per_domain": per_domain_out,
        "original_records_sha256": sha256_bytes(
            (OUT / "TITLE-LICENSE-RECORDS.json").read_bytes()
        ),
        "original_decisions_sha256": sha256_bytes(
            (OUT / "TITLE-LICENSE-DECISIONS.json").read_bytes()
        ),
        "resolution_sha256": RESOLUTION_SHA256,
        "input_package_sha256": orig_manifest.get("input_package_sha256"),
        "decisions_sha256": sha256_bytes(decisions_path.read_bytes()),
        "records_sha256": sha256_bytes(records_path.read_bytes()),
        "records": revised_records,
    }
    manifest_path = OUT / "TITLE-LICENSE-MANIFEST-REVISED.json"
    write_json(manifest_path, manifest)

    lines = [
        "# Dataset B Title-License Adjudication (revised, descriptive erratum)",
        "",
        "```text",
        "n : 66",
        f"TITLE_LICENSES_O          : {counts['TITLE_LICENSES_O']}",
        f"TITLE_DOES_NOT_LICENSE_O  : {counts['TITLE_DOES_NOT_LICENSE_O']}",
        "descriptive correction per TITLE_LICENSE_DESCRIPTIVE_ERRATUM_RESOLUTION_AUTHORIZED:",
        "B176, B183 flipped TITLE_LICENSES_O -> TITLE_DOES_NOT_LICENSE_O;",
        "quota terminal unchanged (DATASET-B-QUOTA-HOLD.md).",
        "```",
        "",
        "## Per-domain (revised)",
        "",
        "| domain | total | TITLE_LICENSES_O | survivors (does-not-license) |",
        "|---|---:|---:|---:|",
    ]
    for domain, v in per_domain_out.items():
        lines.append(
            f"| {domain} | {v['total']} | {v['TITLE_LICENSES_O']} | "
            f"{v['TITLE_DOES_NOT_LICENSE_O']} |"
        )
    lines.append(
        f"| **total** | **66** | **{counts['TITLE_LICENSES_O']}** | "
        f"**{counts['TITLE_DOES_NOT_LICENSE_O']}** |"
    )
    write_text(OUT / "TITLE-LICENSE-REPORT-REVISED.md", "\n".join(lines))

    print("title_license_erratum=COMPLETE")
    print("decision_counts=" + json.dumps(dict(sorted(counts.items()))))
    print("validation_survivors=" + str(per_domain_out["validation"]["TITLE_DOES_NOT_LICENSE_O"]))
    print(f"decisions_revised_sha256={manifest['decisions_sha256']}")
    print(f"records_revised_sha256={manifest['records_sha256']}")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
