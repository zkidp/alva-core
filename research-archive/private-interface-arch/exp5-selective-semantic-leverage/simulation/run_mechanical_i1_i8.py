#!/usr/bin/env python3
"""C001 mechanical I1-I8 run (pre-qualification, mechanical-only).

Executes only the I1-I8 mechanical gates via the same loader/gate
implementation as qualify_candidate.qualify(). Does NOT compute a QUALIFIED /
UNQUALIFIED verdict and does NOT write a qualification record. Amendment 03:
I4 reads the frozen corpus identity binding artifact and operates on the
exact canonical corpus blob bytes only.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

import qualify_candidate as qc


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--governance-freeze", type=Path, required=True)
    parser.add_argument("--slot-manifest", type=Path, required=True)
    parser.add_argument("--prior-task-corpus", type=Path, required=True)
    parser.add_argument("--prior-task-corpus-binding", type=Path, required=True)
    parser.add_argument("--candidate-dir", type=Path, required=True)
    parser.add_argument("--author-a-stage-freeze", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    corpus_binding = qc._load(args.prior_task_corpus_binding)
    corpus_identity = qc.verify_corpus_repo_identity(
        corpus_binding, args.prior_task_corpus
    )
    if not corpus_identity["pass"]:
        payload = {
            "record": "E5_C001_MECHANICAL_I1_I8_RUN",
            "status": "FAIL_CLOSED_CORPUS_IDENTITY",
            "candidate_id": "C001",
            "reason": corpus_identity["problems"],
        }
        args.output.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return 1
    materialized, canonical_corpus_bytes, materialize_reason = (
        qc._materialize_canonical_corpus_bytes(corpus_binding)
    )
    if not materialized:
        payload = {
            "record": "E5_C001_MECHANICAL_I1_I8_RUN",
            "status": "FAIL_CLOSED_CORPUS_MATERIALIZATION",
            "candidate_id": "C001",
            "reason": materialize_reason,
        }
        args.output.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return 1

    gates = qc.mechanical_i1_i8(
        governance_freeze=qc._load(args.governance_freeze),
        slot_manifest=qc._load(args.slot_manifest),
        prior_task_corpus_binding=corpus_binding,
        canonical_corpus_bytes=canonical_corpus_bytes,
        candidate_dir=args.candidate_dir,
        author_a_stage_freeze=qc._load(args.author_a_stage_freeze),
    )
    payload = {
        "record": "E5_C001_MECHANICAL_I1_I8_RUN",
        "status": "MECHANICAL_ONLY_NO_VERDICT",
        "candidate_id": "C001",
        "gates": gates,
        "all_pass": all(g["pass"] for g in gates),
        "corpus_binding": {
            "path": corpus_binding["path"],
            "canonical_commit": corpus_binding["canonical_commit"],
            "git_blob_object_id": corpus_binding["git_blob_object_id"],
            "canonical_raw_sha256": corpus_binding["canonical_raw_sha256"],
            "historical_host_crlf_sha256": corpus_binding[
                "historical_host_crlf_sha256"
            ],
            "classification": corpus_binding["classification"],
            "normative_i4_bytes": corpus_binding["normative_i4_bytes"],
        },
        "note": "Mechanical-only execution. No qualification verdict is issued; "
                "formal qualification decision remains NOT_AUTHORIZED until "
                "protocol-owner review of this run.",
    }
    args.output.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
