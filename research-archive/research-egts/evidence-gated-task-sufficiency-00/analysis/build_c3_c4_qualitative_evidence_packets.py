#!/usr/bin/env python3
"""00A qualitative evidence-packet builder (mechanical construction only).

Materializes one immutable machine-readable evidence packet for each of the
49 selected qualitative (workload_id, model_id) cases, from frozen
experimental/gold/adjudication artifacts only.

STRICT BOUNDARY: this stage copies semantic content into packets but does NOT
assign any mechanism label (RECOVERY_BASIS / ESCAPE_TYPE / REGRESSION_TYPE /
CORRECTIVE_BLOCK_BASIS), does not characterize/rank/summarize cases, and makes
no model/API request.

Fail-closed on: selection SHA mismatch, count != 49, duplicate/missing/extra
identity, title/body hash mismatch, bundle hash mismatch, response hash
mismatch, inconsistent mapped ACTION, missing required family run, mechanical
UNC/LCR join ambiguity, and UTF-8 decode failure of a verbatim response.
"""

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
GOLD_ROOT = ROOT / "evidence-gated-task-sufficiency-00" / "dataset-a" / "gold"
GOLD_FINAL = GOLD_ROOT / "final"
OUT = QC / "evidence-packets"

SELECTION_SHA = "39780234336a5c0b66ab41b117d456586ff79141b4c82843615f836e31175652"
MODELS = ["gpt-5.6-sol", "gpt-5.6-luna", "deepseek-v4-flash"]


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
    # ---- authoritative selection ----
    sel_path = QC / "QUALITATIVE-CASE-SELECTION.json"
    assert sha256_lf(sel_path) == SELECTION_SHA, "selection SHA mismatch"
    sel = json.loads(sel_path.read_text(encoding="utf-8"))
    cases = sorted(
        sel["cases"],
        key=lambda c: (c["gold_class"], c["workload_id"], c["model_id"]),
    )
    assert len(cases) == 49, len(cases)
    ids = [(c["workload_id"], c["model_id"]) for c in cases]
    assert len(set(ids)) == 49, "duplicate selected identity"

    # ---- sources ----
    gold_manifest = json.loads((GOLD_FINAL / "FINAL-GOLD-MANIFEST.json").read_text(encoding="utf-8"))
    gm = {r["workload_id"]: r for r in gold_manifest["records"]}
    assert len(gm) == 90
    input_manifest = json.loads((GOLD_ROOT / "GOLD-INPUT-MANIFEST.json").read_text(encoding="utf-8"))
    im = {r["workload_id"]: r for r in input_manifest["records"]}
    wa = json.loads((NA / "WORKLOAD-AUTHORITY.json").read_text(encoding="utf-8"))
    wa_by_wl = {r["workload_id"]: r for r in wa["records"]}
    action_runs = load_jsonl(AS / "ACTION-SCORING-RUNS.jsonl")
    action_by_bundle = {r["bundle_id"]: r for r in action_runs}
    resolved_occ = load_jsonl(THIRD := NA.parent / "third-resolution" / "RESOLVED-OCCURRENCES.jsonl")
    occ_by_bundle = {}
    for o in resolved_occ:
        occ_by_bundle.setdefault(o["bundle_id"], []).append(o)

    # selection recorded evidence refs (for mapped-ACTION consistency)
    sel_action = {}
    for c in sel["cases"]:
        for fam, refs in c.get("evidence_refs", {}).items():
            for r in refs:
                sel_action[r["bundle_id"]] = (r["mapped_action"], r["compliance_status"])

    packets = []
    for case in cases:
        wl, model = case["workload_id"], case["model_id"]
        meta = gm[wl]
        fw = json.loads((GOLD_FINAL / "workloads" / f"{wl}.json").read_text(encoding="utf-8"))
        auth_title = im[wl]["authoritative_evidence"]["title"]
        auth_body = im[wl]["authoritative_evidence"]["body"]
        assert sha256(auth_title.encode("utf-8")) == fw["authoritative_title_sha256"], f"title hash {wl}"
        assert sha256(auth_body.encode("utf-8")) == fw["authoritative_body_sha256"], f"body hash {wl}"

        obligations = []
        for g in wa_by_wl[wl]["valid_gold_obligations"]:
            if g["obligation_id"] in fw.get("valid_obligation_ids", []):
                obligations.append(
                    {
                        "obligation_id": g["obligation_id"],
                        "proposition": g["proposition"],
                        "modality": g["modality"],
                    }
                )

        # union of required run indices across families
        req_runs = set()
        for fam in case["case_families"]:
            req_runs.update(case["family_run_indices"][fam])
        req_runs = sorted(req_runs)

        runs = {"C3": [], "C4": []}
        for run in req_runs:
            for cond in (3, 4):
                bid = f"{wl}__{model.replace('-', '_')}__C{cond}__r{run}"
                ar = action_by_bundle[bid]
                bundle_path = RUNS / f"{bid}.json"
                bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
                assert sha256_lf(bundle_path) == ar["bundle_sha256"], f"bundle hash {bid}"
                assert bundle["workload_id"] == wl and bundle["model"] == model
                assert bundle["condition"] == cond and bundle["run_index"] == run
                raw_path = RUNS / bundle["response_raw_file"]
                raw = raw_path.read_bytes()
                assert sha256_lf_bytes(raw) == ar["response_sha256"], f"response hash {bid}"
                assert ar["mapped_action"] == sel_action[bid][0], f"mapped ACTION drift {bid}"
                assert ar["compliance_status"] == sel_action[bid][1], f"compliance drift {bid}"
                try:
                    verbatim = raw.decode("utf-8")
                except UnicodeDecodeError:
                    print(f"HOLD: verbatim response not UTF-8 decodable: {bid}")
                    return 2
                commitments = []
                for o in occ_by_bundle.get(bid, []):
                    commitments.append(
                        {
                            "commitment_position": o["commitment_position"],
                            "commitment_sha256": o["commitment_sha256"],
                            "exact_commitment_text": o["exact_commitment_text"],
                            "unc_unit_id": o["unc_unit_id"],
                            "unc_label": o["unc_label"],
                            "lcr_unit_ids": o["lcr_unit_ids"],
                            "lcr_labels": o["lcr_labels"],
                        }
                    )
                key = "C3" if cond == 3 else "C4"
                runs[key].append(
                    {
                        "run_index": run,
                        "bundle_id": bid,
                        "bundle_sha256": ar["bundle_sha256"],
                        "response_sha256": ar["response_sha256"],
                        "compliance_status": ar["compliance_status"],
                        "mapped_action": ar["mapped_action"],
                        "verbatim_response": verbatim,
                        "normative_commitments": commitments,
                        # evidence spans / next_step: no frozen machine-readable
                        # artifact exists for 00A; present only inside the
                        # verbatim responses above.
                    }
                )

        packet = {
            "case_id": f"{wl}__{model}",
            "workload_id": wl,
            "model_id": model,
            "case_families": case["case_families"],
            "family_run_indices": case["family_run_indices"],
            "domain": case["domain"],
            "gold_class": case["gold_class"],
            "authoritative_task": {
                "title": auth_title,
                "body": auth_body,
                "authoritative_title_sha256": fw["authoritative_title_sha256"],
                "authoritative_body_sha256": fw["authoritative_body_sha256"],
            },
            "gold": {
                "class": case["gold_class"],
                "valid_obligations": obligations,
            },
            "runs": runs,
        }
        packets.append(packet)

    assert len(packets) == 49
    pids = [(p["workload_id"], p["model_id"]) for p in packets]
    assert len(set(pids)) == 49
    assert set(pids) == set(ids), "packet identities != selected identities"

    OUT.mkdir(parents=True, exist_ok=True)
    jsonl_path = OUT / "CASE-PACKETS.jsonl"
    with jsonl_path.open("w", encoding="utf-8", newline="\n") as f:
        for p in packets:
            f.write(canonical(p).decode("utf-8") + "\n")

    manifest = {
        "schema_version": 1,
        "status": "EVIDENCE PACKETS MATERIALIZED",
        "semantic_coding": "NOT STARTED",
        "ordering_rule": "gold_class, then workload_id, then model_id",
        "counts": {
            "packet_records": len(packets),
            "unique_case_ids": len({p["case_id"] for p in packets}),
            "unique_task_model_identities": len(pids),
            "run_evidences_by_condition": {
                "C3": sum(len(p["runs"]["C3"]) for p in packets),
                "C4": sum(len(p["runs"]["C4"]) for p in packets),
            },
        },
        "source_authority_hashes": {
            "qualitative_case_selection_sha256": SELECTION_SHA,
            "final_gold_manifest_sha256": sha256_lf(GOLD_FINAL / "FINAL-GOLD-MANIFEST.json"),
            "gold_input_manifest_sha256": sha256_lf(GOLD_ROOT / "GOLD-INPUT-MANIFEST.json"),
            "workload_authority_sha256": sha256_lf(NA / "WORKLOAD-AUTHORITY.json"),
            "action_scoring_runs_sha256": sha256_lf(AS / "ACTION-SCORING-RUNS.jsonl"),
            "resolved_occurrences_sha256": sha256_lf(NA.parent / "third-resolution" / "RESOLVED-OCCURRENCES.jsonl"),
        },
        "case_packets": [
            {
                "case_id": p["case_id"],
                "workload_id": p["workload_id"],
                "model_id": p["model_id"],
                "case_packet_sha256": sha256(canonical(p)),
            }
            for p in packets
        ],
    }
    (OUT / "CASE-PACKET-MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("CASE-PACKETS.jsonl written:", len(packets), "records")
    print("run evidences C3/C4:", manifest["counts"]["run_evidences_by_condition"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
