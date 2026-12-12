#!/usr/bin/env python3
"""Build the E5 task-construction governance manifests (no candidate content).

P0-29 fix: no candidate is labeled formal/reserve before seed reveal. All 216
prospective candidates carry selection_status=UNSELECTED. Formal quota and
surplus live only in stratum metadata, never on candidate rows.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence


APPLICABLE_FAMILIES = ("set_effect", "rename_entity", "migrate_signature")
INTENTS = ("single", "mixed")
COORDINATION = ("low", "middle", "high")

QUOTA = {
    ("set_effect", "single"): {"low": 7, "middle": 7, "high": 6},
    ("set_effect", "mixed"): {"low": 7, "middle": 6, "high": 7},
    ("rename_entity", "single"): {"low": 6, "middle": 7, "high": 7},
    ("rename_entity", "mixed"): {"low": 7, "middle": 7, "high": 6},
    ("migrate_signature", "single"): {"low": 7, "middle": 6, "high": 7},
    ("migrate_signature", "mixed"): {"low": 6, "middle": 7, "high": 7},
}
NEUTRAL_QUOTA = 16


def surplus(formal_quota: int) -> int:
    return max(2, -(-25 * formal_quota // 100))


def stratum_metadata() -> list[dict]:
    strata = []
    for family, intent in (
        (f, i) for f in APPLICABLE_FAMILIES for i in INTENTS
    ):
        for coord in COORDINATION:
            q = QUOTA[(family, intent)][coord]
            strata.append(
                {
                    "stratum_id": f"app-{family}-{intent}-{coord}",
                    "kind": "applicable",
                    "formal_quota": q,
                    "candidate_surplus": surplus(q),
                    "candidate_count": q + surplus(q),
                }
            )
    for coord in COORDINATION:
        strata.append(
            {
                "stratum_id": f"neu-{coord}",
                "kind": "neutral",
                "formal_quota": NEUTRAL_QUOTA,
                "candidate_surplus": surplus(NEUTRAL_QUOTA),
                "candidate_count": NEUTRAL_QUOTA + surplus(NEUTRAL_QUOTA),
            }
        )
    return strata


DOMAIN_CLASSES = (
    "data-pipeline",
    "state-machine",
    "schema-migration",
    "persistence",
    "protocol",
    "observability",
    "workflow",
    "resource-lifecycle",
    "authz-boundary",
)


def domain_catalog() -> list[dict]:
    return [
        {
            "domain_class": cls,
            "semantic_setting": SETTINGS[cls],
            "allowed_constructs": ALLOWED[cls],
            "source_provenance_rule": (
                "real workload or maintenance scenario; no manufactured tasks; "
                "no E4 trajectories, failed-run traces, or task-specific repair patterns"
            ),
            "prohibited_outcome_information": (
                "no E5 simulation, sensitivity, or expected-outcome content"
            ),
        }
        for cls in DOMAIN_CLASSES
    ]


SETTINGS = {
    "data-pipeline": "batch or streaming data transformation with ordering/aggregation semantics",
    "state-machine": "multi-state transition system with explicit transition constraints",
    "schema-migration": "persisted schema evolution with backward-compatible decoding",
    "persistence": "durable storage with read/write consistency obligations",
    "protocol": "message or request/response exchange with framing/validation rules",
    "observability": "instrumentation and metric/event emission tied to behavior",
    "workflow": "multi-step orchestration with dependency and failure semantics",
    "resource-lifecycle": "acquire/use/release lifecycle with cleanup obligations",
    "authz-boundary": "permission/authorization checks on protected operations",
}

ALLOWED = {
    "data-pipeline": "sequence/collection operations, transforms, joins",
    "state-machine": "state enums, transition tables, guards",
    "schema-migration": "versioned records, decode/upgrade paths",
    "persistence": "storage records, transactional writes",
    "protocol": "framed messages, validation predicates",
    "observability": "events, metrics, structured logs",
    "workflow": "step declarations, dependencies, retries",
    "resource-lifecycle": "handles, ownership markers, cleanup paths",
    "authz-boundary": "subjects, roles, permission predicates",
}


def build_candidates(strata: list[dict]) -> list[dict]:
    candidates = []
    cid = 1
    for stratum in strata:
        for _ in range(stratum["candidate_count"]):
            candidates.append(
                {
                    "candidate_id": f"C{cid:03d}",
                    "stratum_id": stratum["stratum_id"],
                    "domain_class": DOMAIN_CLASSES[cid % len(DOMAIN_CLASSES)],
                    "selection_status": "UNSELECTED",
                }
            )
            cid += 1
    return candidates


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    strata = stratum_metadata()
    candidates = build_candidates(strata)

    (args.output_dir / "TASK-SLOT-MANIFEST.json").write_text(
        json.dumps(
            {
                "manifest": "E5_TASK_SLOT_MANIFEST",
                "version": 2,
                "strata": strata,
                "candidates": candidates,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    formal_target = sum(s["formal_quota"] for s in strata)
    surplus_target = sum(s["candidate_surplus"] for s in strata)
    (args.output_dir / "CANDIDATE-ID-MANIFEST.json").write_text(
        json.dumps(
            {
                "manifest": "E5_CANDIDATE_ID_MANIFEST",
                "version": 2,
                "candidate_pool_count": len(candidates),
                "formal_target_count": formal_target,
                "candidate_surplus_count": surplus_target,
                "note": (
                    "No candidate is pre-labeled formal or reserve. "
                    "Formal/reserve is determined only by secret-seed reveal "
                    "after candidate bytes and qualification decisions are frozen."
                ),
                "candidates": candidates,
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    (args.output_dir / "DOMAIN-CATALOG.json").write_text(
        json.dumps(
            {
                "manifest": "E5_DOMAIN_CATALOG",
                "version": 1,
                "domains": domain_catalog(),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )

    dom = {c["candidate_id"]: c["domain_class"] for c in candidates}
    (args.output_dir / "DOMAIN-POOL-MANIFEST.json").write_text(
        json.dumps(
            {
                "manifest": "E5_DOMAIN_POOL_MANIFEST",
                "version": 2,
                "mapping": dom,
                "note": (
                    "candidate_id -> domain_class frozen before content; "
                    "domain semantics defined in DOMAIN-CATALOG.json; "
                    "no domain swap mid-construction"
                ),
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
