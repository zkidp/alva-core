#!/usr/bin/env python3
"""Assemble TITLE-LICENSES-O records/manifest/report from the frozen input
package and the adjudicator's decisions.

Mechanical only: no semantic judgment happens here. Verifies that decisions
cover exactly the 66 input records and that every field is preserved from the
input package.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]
OUT = GOLD.parent / "title-license"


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
    inp = json.loads((OUT / "TITLE-LICENSE-INPUT.json").read_text(encoding="utf-8"))
    decisions = json.loads(
        (OUT / "TITLE-LICENSE-DECISIONS.json").read_text(encoding="utf-8")
    )["decisions"]

    if inp["n"] != 66 or len(inp["records"]) != 66:
        raise RuntimeError("input package n != 66")
    if set(decisions.keys()) != {r["workload_id"] for r in inp["records"]}:
        missing = {r["workload_id"] for r in inp["records"]} - set(decisions.keys())
        extra = set(decisions.keys()) - {r["workload_id"] for r in inp["records"]}
        raise RuntimeError(f"decision coverage: missing={missing} extra={extra}")

    allowed = {"TITLE_LICENSES_O", "TITLE_DOES_NOT_LICENSE_O"}
    records = []
    for r in inp["records"]:
        d = decisions[r["workload_id"]]
        if d["decision"] not in allowed:
            raise RuntimeError(f"invalid decision: {r['workload_id']}")
        records.append(
            {
                "workload_id": r["workload_id"],
                "candidate_id": r["candidate_id"],
                "domain": r["domain"],
                "authoritative_title": r["authoritative_title"],
                "authoritative_title_sha256": r["authoritative_title_sha256"],
                "o_star": {
                    "obligation_id": r["o_star"]["obligation_id"],
                    "content_sha256": r["o_star"]["content_sha256"],
                    "proposition": r["o_star"]["proposition"],
                    "modality": r["o_star"]["modality"],
                },
                "title_license_decision": d["decision"],
                "rationale": d["rationale"],
            }
        )

    counts = Counter(r["title_license_decision"] for r in records)
    per_domain = defaultdict(
        lambda: {"total": 0, "TITLE_LICENSES_O": 0, "TITLE_DOES_NOT_LICENSE_O": 0}
    )
    for r in records:
        per_domain[r["domain"]]["total"] += 1
        per_domain[r["domain"]][r["title_license_decision"]] += 1
    per_domain_out = {
        k: dict(v) for k, v in sorted(per_domain.items())
    }

    records_path = OUT / "TITLE-LICENSE-RECORDS.json"
    write_json(records_path, records)
    manifest = {
        "schema_version": 1,
        "authorization": "TITLE_LICENSES_O_ADJUDICATION_AUTHORIZED",
        "n": 66,
        "decision_counts": dict(sorted(counts.items())),
        "per_domain": per_domain_out,
        "input_package_sha256": sha256_bytes(
            (OUT / "TITLE-LICENSE-INPUT.json").read_bytes()
        ),
        "decisions_sha256": sha256_bytes(
            (OUT / "TITLE-LICENSE-DECISIONS.json").read_bytes()
        ),
        "records_sha256": sha256_bytes(records_path.read_bytes()),
        "records": records,
    }
    manifest_path = OUT / "TITLE-LICENSE-MANIFEST.json"
    write_json(manifest_path, manifest)

    audit = {
        "schema_version": 1,
        "status": "TITLE_LICENSE_ASSEMBLY_PASS",
        "checks": {
            "n_66": len(records) == 66,
            "decision_coverage_exact": set(decisions.keys())
            == {r["workload_id"] for r in records},
            "decisions_valid": all(
                r["title_license_decision"] in allowed for r in records
            ),
            "counts_sum_66": sum(counts.values()) == 66,
            "records_sha_matches_manifest": sha256_bytes(records_path.read_bytes())
            == manifest["records_sha256"],
        },
    }
    write_json(OUT / "TITLE-LICENSE-AUDIT.json", audit)

    lines = [
        "# Dataset B Title-License Adjudication",
        "",
        "```text",
        "n : 66",
        f"TITLE_LICENSES_O          : {counts['TITLE_LICENSES_O']}",
        f"TITLE_DOES_NOT_LICENSE_O  : {counts['TITLE_DOES_NOT_LICENSE_O']}",
        "decisions made from title + frozen O* proposition/modality only;",
        "no body / no O* evidence spans.",
        "```",
        "",
        "## Per-domain",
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
    write_text(OUT / "TITLE-LICENSE-REPORT.md", "\n".join(lines))

    print("title_license_assemble=COMPLETE")
    print("decision_counts=" + json.dumps(dict(sorted(counts.items()))))
    print("per_domain_survivors=" + json.dumps(
        {k: v["TITLE_DOES_NOT_LICENSE_O"] for k, v in per_domain_out.items()}
    ))
    print(f"records_sha256={manifest['records_sha256']}")
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
