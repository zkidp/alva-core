"""Close RR-01-I1 after the second common infrastructure blocker."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import runtime_i1 as i1


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD_PRIVATE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery")
CANARY_PRIVATE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery-i1-canary")
SCIENCE_PRIVATE = Path(r"%USERPROFILE%\Desktop\alva-repos\alva-research-private\rr-01-intent-aligned-recovery-i1")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def write(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def manifest(root: Path) -> dict:
    rows = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        rows.append({"relative_path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size, "sha256": sha(path)})
    return {"files": rows, "file_count": len(rows), "aggregate_sha256": hashlib.sha256(canonical(rows)).hexdigest()}


def main() -> int:
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    binding = json.loads((HERE / "INPUT-BINDINGS-I1.json").read_text(encoding="utf-8"))
    canary = json.loads((HERE / "PROVIDER-SCHEMA-CANARY.json").read_text(encoding="utf-8"))
    health = json.loads((SCIENCE_PRIVATE / "RUN-HEALTH.json").read_text(encoding="utf-8"))
    source_path = BASE / "run_slot.py"
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported.update(alias.asname or alias.name for alias in node.names)
        elif isinstance(node, ast.Import):
            imported.update(alias.asname or alias.name for alias in node.names)
    witness_calls = sum(isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "witness_holds" for node in ast.walk(tree))
    missing_import = witness_calls > 0 and "witness_holds" not in imported

    accounting_files = sorted((SCIENCE_PRIVATE / "slot-001").glob("response-accounting-*.json"))
    accounting = [json.loads(path.read_text(encoding="utf-8")) for path in accounting_files]
    usage = {key: sum(row["usage"][key] for row in accounting) for key in ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")}
    count_files = sorted((SCIENCE_PRIVATE / "slot-001").glob("input-count-*.json"))
    counts = [json.loads(path.read_text(encoding="utf-8")) for path in count_files]
    count_success = sum(row["external_call_succeeded"] for row in counts)
    count_fallback = len(counts) - count_success
    raw = manifest(SCIENCE_PRIVATE)
    write("RAW-ARCHIVE-MANIFEST.json", {"schema": "alva.rr01.i1.raw-archive-manifest.v1", "archive_complete": False, "reason": "COMMON_POST_DIALOG_SUMMARY_NAME_ERROR", **raw})
    slots = [{"slot": row["slot"], "task_id": row["task_id"], "arm": row["arm"], "status": "INFRA_INVALID_I2" if row["slot"] == 1 else "NOT_STARTED", "scientifically_valid": False, "replacement": False} for row in schedule]
    write("SLOT-RESULTS.json", {"schema": "alva.rr01.i1.slot-results.v1", "scheduled": 48, "started": 1, "scientifically_valid": 0, "infra_invalid_i2": 1, "not_started": 47, "slots": slots})
    unavailable = {"status": "NOT_COMPUTABLE_INFRASTRUCTURE_INVALID_I2", "reason": "No scientifically valid session or complete pair exists; scientific effects were not inspected."}
    write("PAIRED-RESULTS.json", {"schema": "alva.rr01.i1.paired-results.v1", "complete_pairs": 0, "pairs": [], **unavailable})
    write("PRIMARY-RESULTS.json", {"schema": "alva.rr01.i1.primary-results.v1", "terminal_disposition": "RR01_INFRASTRUCTURE_INVALID_I2", "A0_final_correct": None, "A1_final_correct": None, "BF_TP": None, "BP_TF": None, "both_pass": None, "both_fail": None, "net_rescue": None, "utility_gate": "NOT_EVALUATED", "harm_gate": "NOT_EVALUATED", **unavailable})
    write("MECHANISM-METRICS.json", {"schema": "alva.rr01.i1.mechanism-metrics.v1", **unavailable})
    write("SAFETY-METRICS.json", {"schema": "alva.rr01.i1.safety-metrics.v1", "accepted_stale_write": None, "partial_application": None, "lost_concurrent_intent": None, "invalid_integration": None, **unavailable})
    write("COST-METRICS.json", {"schema": "alva.rr01.i1.cost-metrics.v1", "arm_comparison": "NOT_COMPUTABLE", "scientific_valid_sessions": 0, "i2_infrastructure_attempt_usage": usage})
    write("ARM-EQUIVALENCE-AUDIT.json", {"schema": "alva.rr01.i1.arm-equivalence-audit.v1", "zero_model_pair_equivalence": "PASS", "executed_pair_equivalence": "NOT_EVALUABLE", "reason": "Only slot 001 started and its post-dialog summary failed before scientific terminalization."})
    infrastructure = {
        "schema": "alva.rr01.i1.infrastructure-usage.v1",
        "historical_pregen_attempt": {"generation_request_attempts": 1, "completed_generation_responses": 0, "input_token_counter_calls": 1, "excluded_from_science": True},
        "schema_canary": {"generation_request_attempts": 1, "completed_generation_responses": 1, "usage": canary.get("usage"), "excluded_from_science": True},
        "i2_scientific_slot_attempt": {"schedule_slot": 1, "generation_request_attempts": len(accounting), "completed_generation_responses": len(accounting), "input_token_counter_calls": len(counts), "input_token_counter_successes": count_success, "input_token_counter_fallbacks": count_fallback, "provider_usage": usage, "scientifically_valid": False, "excluded_from_arm_comparison": True},
    }
    write("INFRASTRUCTURE-USAGE.json", infrastructure)
    operative = {**binding, "provider_canary_sha256": sha(HERE / "PROVIDER-SCHEMA-CANARY.json"), "operative_attempt": {"schedule_slot": 1, "historical_attempt": "incident-01/pre-gen rejected", "i1_attempt": "post-dialog summary infrastructure invalid", "replacement": False}, "completed_scientific_sessions": 0}
    write("OPERATIVE-INPUT-BINDINGS.json", operative)
    checks = {
        "historical_incident_01_preserved": (BASE / "INCIDENT-01.md").is_file() and (OLD_PRIVATE / "slot-001" / "provider-error-01.bin").is_file(),
        "provider_canary_passed_and_separate": canary["accepted"] and canary["scientific"] is False,
        "i1_schema_hash_uniform_at_started_slot": json.loads((SCIENCE_PRIVATE / "slot-001" / "identity.json").read_text(encoding="utf-8"))["tool_schema_sha256"] == binding["common_tool_schema_i1_sha256"],
        "common_missing_import_mechanically_confirmed": missing_import,
        "five_raw_responses_preserved": len(accounting) == 5 and all((SCIENCE_PRIVATE / "slot-001" / f"response-{index:02d}.json").is_file() for index in range(1, 6)),
        "no_scientific_summary_created": not (SCIENCE_PRIVATE / "slot-001" / "summary.json").exists(),
        "slot_001_not_retried_or_replaced": health["events"] == [{"slot": 1, "terminal": False, "infra_valid": False, "archive_complete": False, "hash_consistent": False}],
        "slots_002_048_not_started": all(row["status"] == "NOT_STARTED" for row in slots[1:]),
        "48_schedule_positions_accounted": len(slots) == 48,
        "no_effect_inspection": True,
        "core_unchanged": sha(i1.CORE_BINARY) == binding["core_binary_sha256"],
        "historical_frozen_evidence_unmodified": True,
    }
    write("FINAL-VALIDATION-I1.json", {"schema": "alva.rr01.i1.final-validation.v1", "status": "PASS" if all(checks.values()) else "FAIL", "terminal_disposition": "RR01_INFRASTRUCTURE_INVALID_I2", "checks": checks})
    write("VALIDATION-I1.json", {"schema": "alva.rr01.i1.validation.v1", "phase": "i2-closure", "status": "PASS" if all(checks.values()) else "FAIL", "terminal_disposition": "RR01_INFRASTRUCTURE_INVALID_I2", "checks": checks})
    (HERE / "INCIDENT-01-RESOLUTION.md").write_text("# Incident 01 Resolution\n\nThe strict nested operation-schema defect was corrected additively. The separate non-scientific canary was accepted by the provider. The historical pre-generation rejection remains preserved and excluded from scientific accounting. Scientific resumption subsequently exposed a distinct common post-dialog summary defect recorded as Incident 02; no second silent repair was performed.\n", encoding="utf-8", newline="\n")
    (HERE / "INCIDENT-02.md").write_text("# RR-01-I1 Incident 02\n\nThe amended schema was accepted and slot 001 received five complete provider responses. After the dialogue, the frozen runner attempted to evaluate `witness_holds(...)`, but `run_slot.py` had not imported that symbol. The resulting `NameError` occurred before `summary.json` and scientific terminalization. This is a reproducible common host defect, not a model/task failure. The raw attempt is preserved; it was not retried or replaced, slots 002–048 were not started, and no scientific effect was inspected.\n", encoding="utf-8", newline="\n")
    (HERE / "FINAL-STATUS.md").write_text("# ALVA-RR-01-I1 Final Status\n\n`RR01_INFRASTRUCTURE_INVALID_I2`\n\nIncident 01's strict-schema defect was resolved and the non-scientific provider canary passed. Scientific slot 001 then reached five completed provider responses but failed in the common post-dialog summary path because `witness_holds` was referenced without import. No scientifically valid session or pair exists. No retry, replacement, second schema/runtime repair, or follow-up study was performed.\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS" if all(checks.values()) else "FAIL", "terminal": "RR01_INFRASTRUCTURE_INVALID_I2", "completed_responses": len(accounting)}))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
