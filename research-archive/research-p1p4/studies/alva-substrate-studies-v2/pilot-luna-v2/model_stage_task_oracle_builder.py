#!/usr/bin/env python3
"""Build reference-blind SS1/SS2 model-stage task oracles."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def build(transform: dict) -> dict:
    if transform["study"] not in {"SS1-V2", "SS2-V2"}:
        raise ValueError("only SS1-V2 and SS2-V2 are supported")
    structural = transform["structural_required"]
    family = transform["family"]
    target = int(transform["expected_increment"])
    predicates = {
        "COMPILER": {"kind": "compiler_pass"},
        "TARGET_ENTITY": {"kind": "function_exists", "value": structural["function"]},
        "ARITY": {"kind": "exact_arity", "function": structural["function"], "value": int(structural["arity"])},
        "EFFECT": {"kind": "exact_effect", "function": structural["function"], "value": structural["effect"]},
        "PRECONDITION": {"kind": "exact_precondition", "function": structural["function"], "value": int(structural["pre_literal"])},
        "BEHAVIOR": {"kind": "exact_increment", "sources": transform["behavior_sources"], "value": target},
        "DEPENDENT_CONSISTENCY": {"kind": "compiler_valid_callers"},
    }
    if transform["study"] == "SS2-V2":
        projection = transform["root_projection"]
        predicates["ROOT_CHANGE_PRESERVED"] = {
            "kind": "root_projection_preserved",
            "operation": projection["operation"],
            "pre_entity": projection["pre_entity"],
            "post_entity": projection["post_entity"],
        }
    return {
        "schema_version": "alva-v2-model-stage-oracle-v1",
        "study": transform["study"],
        "candidate_id": transform.get("candidate_id"),
        "family": family,
        "predicates": predicates,
        "reference_tree_consumed": False,
        "task_statement_builder_imported": False,
        "derivation_input_sha256": hashlib.sha256(canonical(transform)).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--transform", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build(json.loads(args.transform.read_text(encoding="utf-8")))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
