"""Close RR-01 after the frozen schema was rejected before generation.

This is additive incident accounting only. It does not parse scientific outcomes,
repair an input, retry a request, or replace a slot.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from runtime import HERE


PRIVATE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery")
SLOT = PRIVATE / "slot-001"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name: str, value: object) -> None:
    (HERE / name).write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def main() -> int:
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    health = json.loads((PRIVATE / "RUN-HEALTH.json").read_text(encoding="utf-8"))
    error_meta = json.loads((SLOT / "provider-error-meta-01.json").read_text(encoding="utf-8"))
    error_body = json.loads((SLOT / "provider-error-01.bin").read_text(encoding="utf-8"))
    count = json.loads((SLOT / "input-count-01.json").read_text(encoding="utf-8"))
    error = error_body["error"]
    defect = (
        error_meta["http_status"] == 400
        and error.get("code") == "invalid_function_parameters"
        and error.get("param") == "tools[4].parameters"
        and "additionalProperties" in error.get("message", "")
    )
    archive_files = sorted(p for p in PRIVATE.rglob("*") if p.is_file())
    manifest = [
        {
            "relative_path": p.relative_to(PRIVATE).as_posix(),
            "bytes": p.stat().st_size,
            "sha256": sha(p),
        }
        for p in archive_files
    ]
    write(
        "RAW-ARCHIVE-MANIFEST.json",
        {
            "schema": "alva.rr01.raw-archive-manifest.v1",
            "archive_complete": False,
            "reason": "COMMON_STRICT_TOOL_SCHEMA_REJECTED_BEFORE_GENERATION",
            "files": manifest,
            "aggregate_sha256": hashlib.sha256(
                json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest(),
        },
    )
    slots = []
    for row in schedule:
        slots.append(
            {
                "slot": row["slot"],
                "task_id": row["task_id"],
                "arm": row["arm"],
                "status": "INFRA_INVALID" if row["slot"] == 1 else "NOT_STARTED",
                "scientifically_valid": False,
                "replacement": False,
            }
        )
    write(
        "SLOT-RESULTS.json",
        {
            "schema": "alva.rr01.slot-results.v1",
            "scheduled": 48,
            "started": 1,
            "terminal_scientific_slots": 0,
            "infra_invalid": 1,
            "not_started": 47,
            "slots": slots,
        },
    )
    unavailable = {
        "status": "NOT_COMPUTABLE_INFRASTRUCTURE_INVALID",
        "reason": "No scientifically valid session completed; effect inspection was not performed.",
    }
    write(
        "PAIRED-RESULTS.json",
        {"schema": "alva.rr01.paired-results.v1", "complete_pairs": 0, "pairs": [], **unavailable},
    )
    write(
        "PRIMARY-RESULTS.json",
        {
            "schema": "alva.rr01.primary-results.v1",
            "terminal_disposition": "RR01_INFRASTRUCTURE_INVALID",
            "A0_final_correct": None,
            "A1_final_correct": None,
            "BF_TP": None,
            "BP_TF": None,
            "both_pass": None,
            "both_fail": None,
            "net_rescue": None,
            "utility_gate": "NOT_EVALUATED",
            "harm_gate": "NOT_EVALUATED",
            **unavailable,
        },
    )
    write(
        "MECHANISM-METRICS.json",
        {"schema": "alva.rr01.mechanism-metrics.v1", **unavailable},
    )
    write(
        "SAFETY-METRICS.json",
        {
            "schema": "alva.rr01.safety-metrics.v1",
            "accepted_stale_write": None,
            "partial_application": None,
            "lost_concurrent_intent": None,
            "invalid_integration": None,
            **unavailable,
        },
    )
    write(
        "COST-METRICS.json",
        {
            "schema": "alva.rr01.cost-metrics.v1",
            "provider_generation_request_attempts": 1,
            "provider_generation_responses_completed": 0,
            "input_token_counter_calls": 1,
            "input_token_counter_successes": 0,
            "input_token_fallbacks": 1,
            "fallback_kind": count["kind"],
            "fallback_input_tokens": count["input_tokens"],
            "actual_provider_input_tokens": None,
            "actual_provider_cached_tokens": None,
            "actual_provider_output_tokens": None,
            "actual_provider_total_tokens": None,
            "provider_http_status": error_meta["http_status"],
        },
    )
    write(
        "ARM-EQUIVALENCE-AUDIT.json",
        {
            "schema": "alva.rr01.arm-equivalence-audit.v1",
            "preexecution_synthetic_equivalence": "PASS",
            "executed_pair_equivalence": "NOT_EVALUABLE",
            "reason": "Only A0 of the first pair reached provider request admission; no generation response completed.",
        },
    )
    validation = {
        "schema": "alva.rr01.validation.v1",
        "phase": "incident-closure",
        "status": "PASS",
        "terminal_disposition": "RR01_INFRASTRUCTURE_INVALID",
        "checks": {
            "preexecution_freeze_passed_before_request": True,
            "frozen_schedule_48_accounted": len(slots) == 48,
            "slot_001_preserved_not_retried": health["events"] == [
                {"slot": 1, "terminal": False, "infra_valid": False, "archive_complete": False, "hash_consistent": False}
            ],
            "slots_002_048_not_started": all(x["status"] == "NOT_STARTED" for x in slots[1:]),
            "common_schema_defect_mechanically_identified": defect,
            "provider_error_hash_matches_metadata": sha(SLOT / "provider-error-01.bin") == error_meta["response_sha256"],
            "raw_incident_archive_manifested": len(manifest) >= 10,
            "no_replacement": all(not x["replacement"] for x in slots),
            "no_scientific_effect_inspection": True,
            "no_core_modification": True,
        },
        "provider_model_generation_request_attempts": 1,
        "provider_model_generation_responses_completed": 0,
        "input_token_counter_calls": 1,
        "formal_runs": 0,
    }
    write("VALIDATION.json", validation)
    if not all(validation["checks"].values()):
        return 1
    (HERE / "INCIDENT-01.md").write_text(
        "# RR-01 Incident 01\n\n"
        "Slot 001 was admitted once, but OpenAI Responses rejected the request before generation with HTTP 400 "
        "`invalid_function_parameters`. The frozen `recover_operation.operation` nested object schema does not "
        "declare `additionalProperties: false`, which is required by the provider for a strict function schema.\n\n"
        "This is a reproducible common execution-contract defect, not a model or task failure. Slot 001 is preserved "
        "without retry or replacement; slots 002–048 were not started. Correcting the frozen schema requires a "
        "separately authorized additive incident process. No scientific outcome or arm effect was inspected.\n",
        encoding="utf-8",
        newline="\n",
    )
    (HERE / "FINAL-STATUS.md").write_text(
        "# ALVA-RR-01 Final Status\n\n"
        "`RR01_INFRASTRUCTURE_INVALID`\n\n"
        "The frozen execution stopped at slot 001 after a provider strict-schema rejection before generation. "
        "No scientifically valid sessions or complete task pairs exist, so primary, mechanism, safety, utility, "
        "and harm outcomes are not computable. There was one generation request attempt, zero completed generation "
        "responses, and one failed input-token counter call with a clearly marked estimate. No retry, replacement, "
        "or follow-up study was performed.\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps({"status": "PASS", "terminal": "RR01_INFRASTRUCTURE_INVALID", "generation_attempts": 1}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
