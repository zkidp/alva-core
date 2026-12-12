#!/usr/bin/env python3
"""E5 formal-selection seed commitment, reveal, and ranking tools.

Implements the preregistered deterministic selection exactly:

  commitment = SHA256("E5-FORMAL-SELECTION-SEED-v1\\n" + seed_hex)
  rank       = SHA256("E5-FORMAL-SELECTION-v2\\n" + seed_hex + "\\n" + candidate_id)

No candidate content is touched. Tools are deterministic and unit-tested.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import secrets
import datetime
from pathlib import Path
from typing import Sequence


SEED_COMMIT_PREFIX = "E5-FORMAL-SELECTION-SEED-v1\n"
SEED_RANK_PREFIX = "E5-FORMAL-SELECTION-v2\n"


class SeedSelectionError(RuntimeError):
    pass


def commitment_sha256(seed_hex: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{64}", seed_hex):
        raise SeedSelectionError("seed must be lowercase [0-9a-f]{64}")
    return hashlib.sha256((SEED_COMMIT_PREFIX + seed_hex).encode("utf-8")).hexdigest()


def rank_sha256(seed_hex: str, candidate_id: str) -> str:
    return hashlib.sha256(
        (SEED_RANK_PREFIX + seed_hex + "\n" + candidate_id).encode("utf-8")
    ).hexdigest()


def select_formal(
    seed_hex: str,
    qualified_by_stratum: dict[str, list[str]],
    formal_quota: dict[str, int],
    slot_manifest: dict[str, Any] | None = None,
) -> dict[str, dict[str, object]]:
    """Return per-stratum formal set and reserve sequence (deterministic)."""
    if slot_manifest is not None:
        frozen_strata = {s["stratum_id"]: s for s in slot_manifest["strata"]}
        frozen_ids = {c["candidate_id"] for c in slot_manifest["candidates"]}
        frozen_assignment = {
            c["candidate_id"]: c["stratum_id"] for c in slot_manifest["candidates"]
        }
        if set(qualified_by_stratum) != set(frozen_strata):
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: stratum set differs from frozen manifest"
            )
        seen: set[str] = set()
        for stratum_id, ids in qualified_by_stratum.items():
            if len(ids) != len(set(ids)):
                raise SeedSelectionError(
                    f"HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: duplicate candidate in {stratum_id}"
                )
            for cid in ids:
                if cid not in frozen_ids:
                    raise SeedSelectionError(
                        f"HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: unknown candidate {cid}"
                    )
                if frozen_assignment[cid] != stratum_id:
                    raise SeedSelectionError(
                        f"HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: {cid} stratum mismatch"
                    )
                if cid in seen:
                    raise SeedSelectionError(
                        f"HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: {cid} in multiple strata"
                    )
                seen.add(cid)
        if set(formal_quota) != set(frozen_strata):
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: quota keys differ from frozen manifest"
            )
        for stratum_id, meta in frozen_strata.items():
            if formal_quota[stratum_id] != meta["formal_quota"]:
                raise SeedSelectionError(
                    f"HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: quota for {stratum_id}"
                )
    outcome = {}
    for stratum_id, qualified in qualified_by_stratum.items():
        quota = formal_quota[stratum_id]
        if len(qualified) < quota:
            raise SeedSelectionError(
                f"HOLD_E5_FORMAL_STRATUM_QUOTA_UNSATISFIABLE: {stratum_id} "
                f"has {len(qualified)} qualified, quota {quota}"
            )
        ranked = sorted(
            qualified, key=lambda cid: (rank_sha256(seed_hex, cid), cid)
        )
        outcome[stratum_id] = {
            "formal": ranked[:quota],
            "reserve": ranked[quota:],
        }
    return outcome


def derive_qualified_by_stratum(
    qualification_decisions: dict[str, Any],
    slot_manifest: dict[str, Any],
) -> dict[str, list[str]]:
    """Mechanically derive qualified_by_stratum from frozen decisions (P0-42)."""
    decisions = qualification_decisions["decisions"]
    if len(decisions) != len(slot_manifest["candidates"]):
        raise SeedSelectionError(
            "HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: "
            "qualification decisions count != candidate universe"
        )
    frozen_ids = {c["candidate_id"] for c in slot_manifest["candidates"]}
    decision_ids = {d["candidate_id"] for d in decisions}
    if decision_ids != frozen_ids:
        raise SeedSelectionError(
            "HOLD_E5_FORMAL_SELECTION_UNIVERSE_MISMATCH: "
            "qualification decisions do not cover exact frozen candidate universe"
        )
    frozen_assignment = {
        c["candidate_id"]: c["stratum_id"] for c in slot_manifest["candidates"]
    }
    out: dict[str, list[str]] = {s["stratum_id"]: [] for s in slot_manifest["strata"]}
    for decision in decisions:
        if decision["verdict"] != "QUALIFIED":
            continue
        cid = decision["candidate_id"]
        stratum = frozen_assignment[cid]
        out[stratum].append(cid)
    return out


def generate_seed() -> str:
    return secrets.token_hex(32)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bound_artifacts(
    *,
    governance_packet: Path,
    task_slot_manifest: Path,
    candidate_id_manifest: Path,
    domain_catalog: Path,
    domain_pool_manifest: Path,
    seed_tool: Path,
) -> dict[str, str]:
    return {
        "bound_governance_packet_sha256": _sha256_file(governance_packet),
        "bound_task_slot_manifest_sha256": _sha256_file(task_slot_manifest),
        "bound_candidate_id_manifest_sha256": _sha256_file(candidate_id_manifest),
        "bound_domain_catalog_sha256": _sha256_file(domain_catalog),
        "bound_domain_pool_manifest_sha256": _sha256_file(domain_pool_manifest),
        "bound_seed_tool_sha256": _sha256_file(seed_tool),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    commit = sub.add_parser("commit")
    commit.add_argument("--seed", type=str, required=True)
    commit.add_argument("--output", type=Path, required=True)
    commit.add_argument("--governance-packet", type=Path, required=True)
    commit.add_argument("--task-slot-manifest", type=Path, required=True)
    commit.add_argument("--candidate-id-manifest", type=Path, required=True)
    commit.add_argument("--domain-catalog", type=Path, required=True)
    commit.add_argument("--domain-pool-manifest", type=Path, required=True)
    commit.add_argument("--seed-tool", type=Path, required=True)
    commit.add_argument("--protocol-owner-identity", type=str, required=True)

    reveal = sub.add_parser("reveal")
    reveal.add_argument("--seed", type=str, required=True)
    reveal.add_argument("--commitment", type=Path, required=True)
    reveal.add_argument("--slot-manifest", type=Path, required=True)
    reveal.add_argument("--governance-packet", type=Path, required=True)
    reveal.add_argument("--candidate-id-manifest", type=Path, required=True)
    reveal.add_argument("--domain-catalog", type=Path, required=True)
    reveal.add_argument("--domain-pool-manifest", type=Path, required=True)
    reveal.add_argument("--seed-tool", type=Path, required=True)
    reveal.add_argument("--qualification-freeze", type=Path, required=True)
    reveal.add_argument("--qualification-decisions", type=Path, required=True)
    reveal.add_argument("--candidate-bytes-freeze", type=Path, required=True)
    reveal.add_argument("--gate-checker", type=Path, required=True)
    reveal.add_argument("--gate-checker-spec", type=Path, required=True)
    reveal.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)

    if args.command == "commit":
        bound = _bound_artifacts(
            governance_packet=args.governance_packet,
            task_slot_manifest=args.task_slot_manifest,
            candidate_id_manifest=args.candidate_id_manifest,
            domain_catalog=args.domain_catalog,
            domain_pool_manifest=args.domain_pool_manifest,
            seed_tool=args.seed_tool,
        )
        payload = {
            "seed_commitment": commitment_sha256(args.seed),
            "commitment_timestamp": datetime.datetime.now(
                datetime.timezone.utc
            ).isoformat(),
            "protocol_owner_identity": args.protocol_owner_identity,
            **bound,
        }
        args.output.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return 0

    if args.command == "reveal":
        commitment = json.loads(args.commitment.read_text(encoding="utf-8"))
        if commitment["seed_commitment"] != commitment_sha256(args.seed):
            raise SeedSelectionError("commitment verification failed")
        # Re-verify all bound files still match the commitment artifact.
        current_bound = _bound_artifacts(
            governance_packet=args.governance_packet,
            task_slot_manifest=args.slot_manifest,
            candidate_id_manifest=args.candidate_id_manifest,
            domain_catalog=args.domain_catalog,
            domain_pool_manifest=args.domain_pool_manifest,
            seed_tool=args.seed_tool,
        )
        mismatches = [
            key
            for key in current_bound
            if commitment.get(key) != current_bound.get(key)
        ]
        if mismatches:
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_BOUND_ARTIFACT_MISMATCH: "
                + ",".join(mismatches)
            )
        # Verify qualification freeze chain.
        q_freeze = json.loads(args.qualification_freeze.read_text(encoding="utf-8"))
        decisions = json.loads(args.qualification_decisions.read_text(encoding="utf-8"))
        if q_freeze["qualification_decisions_sha256"] != _sha256_file(
            args.qualification_decisions
        ):
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_BOUND_ARTIFACT_MISMATCH: "
                "qualification decisions SHA mismatch"
            )
        if q_freeze["candidate_bytes_freeze_sha256"] != _sha256_file(
            args.candidate_bytes_freeze
        ):
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_BOUND_ARTIFACT_MISMATCH: "
                "candidate bytes freeze SHA mismatch"
            )
        if q_freeze["gate_checker_sha256"] != _sha256_file(args.gate_checker):
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_BOUND_ARTIFACT_MISMATCH: "
                "gate checker SHA mismatch"
            )
        if q_freeze["gate_checker_spec_sha256"] != _sha256_file(
            args.gate_checker_spec
        ):
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_BOUND_ARTIFACT_MISMATCH: "
                "gate checker spec SHA mismatch"
            )
        if q_freeze["record_count"] != len(decisions["decisions"]):
            raise SeedSelectionError(
                "HOLD_E5_FORMAL_SELECTION_BOUND_ARTIFACT_MISMATCH: "
                "qualification record count mismatch"
            )
        slot_manifest = json.loads(args.slot_manifest.read_text(encoding="utf-8"))
        qualified_by_stratum = derive_qualified_by_stratum(decisions, slot_manifest)
        formal_quota = {
            s["stratum_id"]: s["formal_quota"] for s in slot_manifest["strata"]
        }
        selected = select_formal(
            args.seed, qualified_by_stratum, formal_quota, slot_manifest
        )
        payload = {
            "seed_reveal": args.seed,
            "commitment_verified": True,
            "reveal_timestamp": datetime.datetime.now(
                datetime.timezone.utc
            ).isoformat(),
            "qualification_decisions_sha256": q_freeze[
                "qualification_decisions_sha256"
            ],
            "qualification_freeze_sha256": _sha256_file(args.qualification_freeze),
            "candidate_bytes_freeze_sha256": q_freeze[
                "candidate_bytes_freeze_sha256"
            ],
            "commitment_artifact_sha256": _sha256_file(args.commitment),
            "selection": selected,
        }
        args.output.write_text(
            json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return 0
    return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SeedSelectionError as exc:
        print(f"HOLD: {exc}", file=__import__("sys").stderr)
        raise SystemExit(2)
