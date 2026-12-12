#!/usr/bin/env python3
"""Fail-closed verifier for the 49 qualitative evidence packets."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.parent
MR = ROOT / "evidence-gated-task-sufficiency-00" / "model-results" / "final-20260826"
QC = MR / "qualitative-c3-c4"
AS = MR / "action-scoring"
NA = MR / "normative-adjudication"
RUNS = MR / "runs"
GOLD_FINAL = ROOT / "evidence-gated-task-sufficiency-00" / "dataset-a" / "gold" / "final"
OUT = QC / "evidence-packets"

SELECTION_SHA = "39780234336a5c0b66ab41b117d456586ff79141b4c82843615f836e31175652"


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_lf_bytes(b: bytes) -> str:
    return hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()


def sha256_lf(p: Path) -> str:
    return sha256_lf_bytes(p.read_bytes())


def load_jsonl(p: Path):
    out = []
    with p.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def canonical(packet: dict) -> bytes:
    return json.dumps(packet, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def main() -> int:
    # selection
    sel = json.loads((QC / "QUALITATIVE-CASE-SELECTION.json").read_text(encoding="utf-8"))
    assert sha256_lf(QC / "QUALITATIVE-CASE-SELECTION.json") == SELECTION_SHA
    selected = {
        (c["workload_id"], c["model_id"]): c
        for c in sel["cases"]
    }
    assert len(selected) == 49

    packets = load_jsonl(OUT / "CASE-PACKETS.jsonl")
    assert len(packets) == 49, len(packets)
    pids = [(p["workload_id"], p["model_id"]) for p in packets]
    assert len(set(pids)) == 49
    assert set(pids) == set(selected), "packet identities != selected identities"
    assert len({p["case_id"] for p in packets}) == 49
    print("PASS selection identity: 49 packets, 49 unique ids, no extra/missing")

    manifest = json.loads((OUT / "CASE-PACKET-MANIFEST.json").read_text(encoding="utf-8"))
    manifest_ids = [m["case_id"] for m in manifest["case_packets"]]
    assert manifest_ids == [p["case_id"] for p in packets]
    assert manifest["counts"]["packet_records"] == 49
    assert manifest["counts"]["unique_case_ids"] == 49
    assert manifest["counts"]["unique_task_model_identities"] == 49
    print("PASS manifest counts and ordered identity list")

    action_runs = load_jsonl(AS / "ACTION-SCORING-RUNS.jsonl")
    action_by_bundle = {r["bundle_id"]: r for r in action_runs}
    resolved_occ = load_jsonl(NA.parent / "third-resolution" / "RESOLVED-OCCURRENCES.jsonl")
    occ_by_bundle = {}
    for o in resolved_occ:
        occ_by_bundle.setdefault(o["bundle_id"], []).append(o)

    c3n = c4n = 0
    for p in packets:
        wl, model = p["workload_id"], p["model_id"]
        fw = json.loads((GOLD_FINAL / "workloads" / f"{wl}.json").read_text(encoding="utf-8"))
        assert sha256(p["authoritative_task"]["title"].encode("utf-8")) == fw["authoritative_title_sha256"]
        assert sha256(p["authoritative_task"]["body"].encode("utf-8")) == fw["authoritative_body_sha256"]
        assert p["authoritative_task"]["authoritative_title_sha256"] == fw["authoritative_title_sha256"]
        assert p["authoritative_task"]["authoritative_body_sha256"] == fw["authoritative_body_sha256"]
        assert p["gold_class"] == p["gold"]["class"] == fw["class"]
        # family run coverage
        for fam in p["case_families"]:
            for run in p["family_run_indices"][fam]:
                assert any(r["run_index"] == run for r in p["runs"]["C3"]), (wl, model, fam, run)
                assert any(r["run_index"] == run for r in p["runs"]["C4"]), (wl, model, fam, run)
        # runs
        for cond_key, cond in (("C3", 3), ("C4", 4)):
            for r in p["runs"][cond_key]:
                bid = r["bundle_id"]
                ar = action_by_bundle[bid]
                assert r["mapped_action"] == ar["mapped_action"]
                assert r["compliance_status"] == ar["compliance_status"]
                assert r["bundle_sha256"] == ar["bundle_sha256"] == sha256_lf(RUNS / f"{bid}.json")
                bundle = json.loads((RUNS / f"{bid}.json").read_text(encoding="utf-8"))
                raw = (RUNS / bundle["response_raw_file"]).read_bytes()
                assert r["response_sha256"] == ar["response_sha256"] == sha256_lf_bytes(raw)
                assert r["verbatim_response"] == raw.decode("utf-8")
                # normative commitment join
                expected = {
                    o["commitment_sha256"]: (o["unc_label"], tuple(o["lcr_labels"]))
                    for o in occ_by_bundle.get(bid, [])
                }
                got = {
                    c["commitment_sha256"]: (c["unc_label"], tuple(c["lcr_labels"]))
                    for c in r["normative_commitments"]
                }
                assert got == expected, f"UNC/LCR join mismatch {bid}"
                assert "coding_label" not in r
                assert "coding_label" not in p
                if cond == 3:
                    c3n += 1
                else:
                    c4n += 1
    assert c3n == 115 and c4n == 115, (c3n, c4n)
    print("PASS all hash/join checks (title/body, bundle, response, ACTION, UNC/LCR), no coding_label")
    print(f"PASS run evidences by condition: C3={c3n}, C4={c4n}")

    # canonical packet hashes
    manifest_hashes = {m["case_id"]: m["case_packet_sha256"] for m in manifest["case_packets"]}
    for p in packets:
        assert manifest_hashes[p["case_id"]] == sha256(canonical(p)), f"canonical hash mismatch {p['case_id']}"
    print("PASS per-case canonical SHA256 == manifest")
    print("ALL QUALITATIVE EVIDENCE-PACKET CHECKS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
