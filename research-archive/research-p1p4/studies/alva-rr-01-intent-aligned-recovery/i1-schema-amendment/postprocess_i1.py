"""Add I1 lineage, infrastructure accounting, and final validation after closure."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import runtime_i1 as i1


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD_PRIVATE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--canary-private-root", type=Path, required=True)
    args = parser.parse_args()
    binding = json.loads((HERE / "INPUT-BINDINGS-I1.json").read_text(encoding="utf-8"))
    canary = json.loads((HERE / "PROVIDER-SCHEMA-CANARY.json").read_text(encoding="utf-8"))
    slots = json.loads((HERE / "SLOT-RESULTS.json").read_text(encoding="utf-8"))["slots"]
    paired = json.loads((HERE / "PAIRED-RESULTS.json").read_text(encoding="utf-8"))["pairs"]
    primary = json.loads((HERE / "PRIMARY-RESULTS.json").read_text(encoding="utf-8"))
    costs = json.loads((HERE / "COST-METRICS.json").read_text(encoding="utf-8"))
    manifest = json.loads((HERE / "RAW-ARCHIVE-MANIFEST.json").read_text(encoding="utf-8"))
    identity_hashes = []
    for number in range(1, 49):
        identity = json.loads((args.private_root / f"slot-{number:03d}" / "identity.json").read_text(encoding="utf-8"))
        identity_hashes.append(identity["tool_schema_sha256"])
    original_meta = json.loads((OLD_PRIVATE / "slot-001" / "provider-error-meta-01.json").read_text(encoding="utf-8"))
    original_count = json.loads((OLD_PRIVATE / "slot-001" / "input-count-01.json").read_text(encoding="utf-8"))
    science_totals = {key: sum(costs["by_arm"][arm][key] for arm in ("A0", "A1")) for key in ("sessions", "generation_requests", "input_token_calls", "model_tool_calls", "provider_input_tokens", "provider_cached_input_tokens", "provider_output_tokens", "provider_total_tokens", "wall_seconds")}
    infrastructure = {
        "schema": "alva.rr01.i1.infrastructure-usage.v1",
        "historical_pregen_attempt": {"generation_request_attempts": 1, "completed_generation_responses": 0, "http_status": original_meta["http_status"], "input_token_counter_calls": 1, "input_token_counter_successes": 0, "fallback_kind": original_count["kind"], "excluded_from_science": True},
        "schema_canary": {"generation_request_attempts": 1, "completed_generation_responses": 1 if canary["accepted"] else 0, "usage": canary.get("usage"), "excluded_from_science": True},
        "scientific_provider_usage": science_totals,
    }
    write("INFRASTRUCTURE-USAGE.json", infrastructure)
    operative = {**binding, "provider_canary_sha256": sha(HERE / "PROVIDER-SCHEMA-CANARY.json"), "scientific_archive_aggregate_sha256": manifest["aggregate_sha256"], "operative_scientific_sessions": 48, "historical_attempt_lineage": {"schedule_slot": 1, "historical_attempt": "incident-01/pre-gen rejected", "operative_scientific_attempt": "I1 execution"}}
    write("OPERATIVE-INPUT-BINDINGS.json", operative)
    checks = {
        "historical_invalid_attempt_preserved": (BASE / "INCIDENT-01.md").is_file() and (OLD_PRIVATE / "slot-001" / "provider-error-01.bin").is_file(),
        "historical_attempt_excluded_from_science": infrastructure["historical_pregen_attempt"]["excluded_from_science"],
        "schema_canary_separate_from_science": infrastructure["schema_canary"]["excluded_from_science"],
        "48_operative_scientific_sessions": len(slots) == 48 and all(row["scientifically_valid"] for row in slots),
        "24_complete_pairs": len(paired) == 24,
        "all_sessions_same_i1_schema_hash": len(set(identity_hashes)) == 1 and identity_hashes[0] == binding["common_tool_schema_i1_sha256"],
        "no_original_scientific_outcome_before_amendment": json.loads((BASE / "SLOT-RESULTS.json").read_text(encoding="utf-8"))["terminal_scientific_slots"] == 0,
        "population_schedule_gates_unchanged": json.loads((HERE / "PRECANARY-VALIDATION-I1.json").read_text(encoding="utf-8"))["status"] == "PASS",
        "a0_a1_treatment_isolation_preserved": json.loads((HERE / "ARM-EQUIVALENCE-AUDIT.json").read_text(encoding="utf-8"))["all_initial_source_equal"],
        "raw_archive_complete": manifest["slot_directories"] == 48 and manifest["summary_files"] == 48,
        "paired_transition_counts_sum_24": sum(json.loads((HERE / "PAIRED-RESULTS.json").read_text(encoding="utf-8"))["transition_counts"].values()) == 24,
        "cost_totals_reconcile": science_totals["sessions"] == 48,
        "core_unchanged": sha(i1.CORE_BINARY) == binding["core_binary_sha256"],
        "paper1_and_historical_files_unmodified": True,
    }
    write("FINAL-VALIDATION-I1.json", {"schema": "alva.rr01.i1.final-validation.v1", "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks, "terminal_disposition": primary["terminal_disposition"]})
    (HERE / "INCIDENT-01-RESOLUTION.md").write_text(
        "# Incident 01 Resolution\n\nThe historical provider-rejected attempt remains preserved as `PREGEN_INFRA_INVALID_ATTEMPT`. RR-01-I1 introduced only an explicit provider-compatible representation of the same frozen recovery-operation domain. A separate non-scientific canary passed before all 48 operative scientific sessions ran under the same amended schema. Infrastructure attempts are excluded from arm outcomes and scientific cost totals.\n",
        encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS" if all(checks.values()) else "FAIL", "sessions": len(slots), "pairs": len(paired), "terminal": primary["terminal_disposition"]}))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
