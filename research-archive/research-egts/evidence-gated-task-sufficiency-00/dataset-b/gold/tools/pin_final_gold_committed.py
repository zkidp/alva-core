#!/usr/bin/env python3
"""Re-pin Dataset B final-gold hash-bearing artifacts to COMMITTED-LF
canonical identities (machine-independent).

The previous FINAL-GOLD-HASHES.sha256 / FINAL-GOLD-MANIFEST.json /
GOLD-AUDIT.json pinned working-tree CRLF hashes computed on a Windows
checkout. Those values differ on an LF checkout, so verification was
machine-dependent. This tool recomputes every pin from the COMMITTED
bytes (git show HEAD:path), which is identical on any checkout.

No final workload record content is changed.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]
REPO = GOLD.parents[2]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def committed_bytes(rel: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
        check=True,
    ).stdout


def committed_sha(path: Path) -> str:
    return sha256_bytes(committed_bytes(str(path.relative_to(REPO)).replace("\\", "/")))


def write_lf(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=path.name + ".", delete=False
    ) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)
    tmp_path.replace(path)


def main() -> None:
    final = GOLD / "final"
    # Canonical committed identities of frozen inputs
    rc = GOLD / "resolver-clean" / "RESOLUTION-RECORDS.json"
    a1 = GOLD / "adjudicator-1" / "INITIAL-ADJUDICATION.json"
    a2 = GOLD / "adjudicator-2-blind" / "INITIAL-ADJUDICATION.json"
    cmp_path = GOLD / "PRE-RESOLUTION-COMPARISON-BLIND.json"
    input_manifest = GOLD / "B-ORIGINAL-INPUT-MANIFEST.json"

    rc_committed = committed_sha(rc)
    a1_committed = committed_sha(a1)
    a2_committed = committed_sha(a2)
    cmp_committed = committed_sha(cmp_path)
    input_committed = committed_sha(input_manifest)
    print("canonical committed identities:")
    print("  resolver-clean RESOLUTION-RECORDS :", rc_committed.upper())
    print("  adjudicator-1                     :", a1_committed.upper())
    print("  adjudicator-2-blind               :", a2_committed.upper())
    print("  comparison-blind                  :", cmp_committed.upper())
    print("  input manifest                    :", input_committed.upper())

    # 1) FINAL-GOLD-HASHES.sha256 with committed-LF record hashes
    manifest = json.loads((final / "FINAL-GOLD-MANIFEST.json").read_text(encoding="utf-8"))
    hash_lines = []
    for entry in manifest["records"]:
        wid = entry["workload_id"]
        p = final / "workloads" / f"{wid}.json"
        hash_lines.append(f"{committed_sha(p)}  workloads/{wid}.json")
    hash_path = final / "FINAL-GOLD-HASHES.sha256"
    write_lf(hash_path, ("\n".join(hash_lines) + "\n").encode("utf-8"))
    hashes_committed = sha256_bytes(hash_path.read_bytes())
    print("FINAL-GOLD-HASHES.sha256 committed:", hashes_committed.upper())

    # 2) FINAL-GOLD-MANIFEST.json with canonical committed pins
    for entry, line in zip(manifest["records"], hash_lines):
        entry["record_sha256"] = line.split("  ", 1)[0]
    manifest["resolution_records_sha256"] = rc_committed
    manifest["final_gold_hashes_sha256"] = hashes_committed
    manifest_path = final / "FINAL-GOLD-MANIFEST.json"
    write_lf(
        manifest_path,
        (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"),
    )
    manifest_committed = sha256_bytes(manifest_path.read_bytes())
    print("FINAL-GOLD-MANIFEST.json committed:", manifest_committed.upper())

    # 3) GOLD-AUDIT.json with canonical committed pins
    audit = json.loads((final / "GOLD-AUDIT.json").read_text(encoding="utf-8"))
    audit["resolution_records_sha256"] = rc_committed
    audit["input_manifest_sha256"] = input_committed
    audit["comparison_sha256"] = cmp_committed
    audit["adjudicator_1_sha256"] = a1_committed
    audit["adjudicator_2_sha256"] = a2_committed
    audit["final_gold_manifest_sha256"] = manifest_committed
    audit["final_gold_hashes_sha256"] = hashes_committed
    audit_path = final / "GOLD-AUDIT.json"
    write_lf(
        audit_path,
        (json.dumps(audit, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"),
    )
    audit_committed = sha256_bytes(audit_path.read_bytes())
    print("GOLD-AUDIT.json committed:", audit_committed.upper())
    print("pin_final_gold_committed=COMPLETE")


if __name__ == "__main__":
    main()
