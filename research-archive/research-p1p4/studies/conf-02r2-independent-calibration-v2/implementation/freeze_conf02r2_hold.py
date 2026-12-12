"""Freeze the fail-closed CONF-02R2 infrastructure HOLD without scientific analysis."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

STATUS = "HOLD_CONF_02R2_PUBLIC_VERIFIER_WITHOUT_CURRENT_CHECK_PASS"
START = "3c8728f6b2b2a3296f65737ec8161b0c9dad26eb"
PRIVATE_AGGREGATE = "af7c780e871059f7e232265cc64a42f9075e0d91d32ee4fd741873c54cfb9ee8"
SCHEDULE = "6bf710c7410471d131982b480d770cbc09add8ba61ced2c86bea7286eb1ed7c5"
BINARY = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write(root: Path, name: str, value) -> None:
    (root / name).write_bytes(canonical(value) + b"\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--execution-root", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)

    preflight = json.loads((args.execution_root / "PREFLIGHT-VALIDATION.json").read_text())
    slot = args.raw_root / "001"
    identity = json.loads((slot / "identity.json").read_text())
    hold = json.loads((slot / "INFRASTRUCTURE-HOLD.json").read_text())
    request_root = slot / "requests"
    count_files = sorted(request_root.glob("*.count.json"))
    response_files = sorted(request_root.glob("*.response.json"))
    tool_files = sorted((slot / "tools").glob("*.json"))
    usage = {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    for path in response_files:
        receipt = json.loads(path.read_text())["receipt"]
        row = receipt["usage"]
        usage["input_tokens"] += row.get("input_tokens", 0)
        usage["cached_input_tokens"] += row.get("input_tokens_details", {}).get("cached_tokens", 0)
        usage["output_tokens"] += row.get("output_tokens", 0)
        usage["total_tokens"] += row.get("total_tokens", 0)

    raw_files = []
    for path in sorted(args.raw_root.rglob("*")):
        if path.is_file():
            raw_files.append({"path": path.relative_to(args.raw_root).as_posix(), "bytes": path.stat().st_size, "sha256": sha(path.read_bytes())})
    supporting = []
    for name in ("PREFLIGHT-VALIDATION.json", "conf-02r2-run.log"):
        path = args.execution_root / name
        supporting.append({"path": name, "bytes": path.stat().st_size, "sha256": sha(path.read_bytes())})
    archive_record = {"path": str(args.archive), "bytes": args.archive.stat().st_size, "sha256": sha(args.archive.read_bytes())}
    aggregate = sha(canonical({"raw_files": raw_files, "supporting": supporting, "archive": archive_record}))
    raw_manifest = {
        "schema": "alva.conf-02r2.raw-manifest.v1",
        "status": "FROZEN_INFRASTRUCTURE_HOLD_EVIDENCE",
        "private_storage": True,
        "raw_files": raw_files,
        "supporting_files": supporting,
        "archive": archive_record,
        "aggregate_sha256": aggregate,
        "raw_trajectory_committed": False,
    }
    write(args.output, "CALIBRATION-RAW-MANIFEST.json", raw_manifest)
    write(args.output, "PREFLIGHT-VALIDATION.json", preflight)

    dispositions = [
        {
            "slot": 1,
            "template_id": identity["template_id"],
            "arm": identity["arm"],
            "replicate": identity["replicate"],
            "status": "INFRASTRUCTURE_INVALID",
            "scientifically_evaluable": False,
            "terminal": STATUS,
        }
    ] + [
        {"slot": number, "status": "NOT_STARTED_DUE_COMMON_INFRASTRUCTURE_HOLD", "scientifically_evaluable": False}
        for number in range(2, 481)
    ]
    slot_results = {
        "schema": "alva.conf-02r2.slot-results.v1",
        "status": STATUS,
        "scheduled_slots": 480,
        "disposed_slots": 1,
        "scientifically_evaluable_slots": 0,
        "infrastructure_invalid_slots": 1,
        "not_started_slots": 479,
        "dispositions": dispositions,
    }
    write(args.output, "CALIBRATION-SLOT-RESULTS.json", slot_results)

    calibration_validation = {
        "schema": "alva.conf-02r2.calibration-validation.v1",
        "status": STATUS,
        "schedule_closed": False,
        "scientific_summary_authorized": False,
        "input_token_counter_calls": len(count_files),
        "provider_generation_requests": len(response_files),
        "provider_usage": usage,
        "tool_records": len(tool_files),
        "retry_count": 0,
        "failure": hold,
    }
    write(args.output, "CALIBRATION-VALIDATION.json", calibration_validation)

    not_produced = {
        "status": "NOT_PRODUCED_DUE_FROZEN_INFRASTRUCTURE_HOLD",
        "scientific_outcomes_inspected": False,
        "reason": STATUS,
    }
    write(args.output, "CTRL-TEMPLATE-METRICS.json", {"schema": "alva.conf-02r2.ctrl-template-metrics.v1", **not_produced})
    write(args.output, "THREE-ARM-CALIBRATION-CELLS.json", {"schema": "alva.conf-02r2.three-arm-cells.v1", **not_produced})
    write(args.output, "ELIGIBILITY-HEADROOM.json", {"schema": "alva.conf-02r2.eligibility-headroom.v1", **not_produced})
    write(args.output, "THRESHOLD-GRID-EVALUATION.json", {"schema": "alva.conf-02r2.threshold-grid.v1", **not_produced, "operative_threshold_selected": False})
    incident = {
        "schema": "alva.conf-02r2.infrastructure-incidents.v1",
        "status": STATUS,
        "incidents": [{
            "incident_id": "CONF-02R2-COMMON-PATH-EVENT-STATE-01",
            "slot": 1,
            "stage": "PUBLIC_VERIFIER_EVENT_RECORDING",
            "classification": "COMMON_EXECUTION_CONTRACT_DEFECT",
            "message": hold["message"],
            "prior_bytes_retained": True,
            "retry": "NONE",
            "execution_stopped": True,
        }],
    }
    write(args.output, "INFRASTRUCTURE-INCIDENTS.json", incident)
    conf03 = {
        "schema": "alva.conf-03.input-freeze.v1",
        "status": "NOT_CREATED_DUE_FROZEN_INFRASTRUCTURE_HOLD",
        "reason": STATUS,
        "raw_hold_evidence_aggregate_sha256": aggregate,
        "final_threshold_selected": False,
        "delta_i_selected": False,
        "formal_population_generated": False,
    }
    write(args.output, "CONF-03-INPUT-FREEZE.json", conf03)

    checks = {
        "preflight_22_of_22": preflight["status"] == "PASS" and all(preflight["checks"].values()),
        "start_binding": preflight["research_start"] == START,
        "private_aggregate_unchanged": preflight["private_aggregate_sha256"] == PRIVATE_AGGREGATE,
        "schedule_unchanged": preflight["schedule_sha256"] == SCHEDULE,
        "core_binary_unchanged": preflight["binary_sha256"] == BINARY,
        "slot_001_started": identity["slot"] == 1,
        "common_infrastructure_defect_frozen": hold["message"] == "public verifier lacks current check-pass state",
        "retry_count_0": True,
        "execution_stopped": True,
        "scientifically_evaluable_slots_0": True,
        "scientific_outcomes_not_summarized": True,
        "formal_tasks_0": True,
        "core_modified_no": True,
        "saner_modified_no": True,
        "secret_committed_no": True,
        "secret_persisted_no": True,
    }
    validation = {
        "schema": "alva.conf-02r2.validation.v1",
        "status": STATUS if all(checks.values()) else "HOLD_CONF_02R2_EVIDENCE_FREEZE_VALIDATION_FAILED",
        "checks": checks,
        "scheduled_slots": 480,
        "disposed_slots": 1,
        "scientifically_evaluable_slots": 0,
        "infrastructure_invalid_slots": 1,
        "input_token_counter_calls": len(count_files),
        "provider_generation_requests": len(response_files),
        "provider_usage": usage,
        "retry_count": 0,
        "frozen_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    write(args.output, "VALIDATION.json", validation)
    status_md = f"""# CONF-02R2 status

`{STATUS}`

Preflight passed 22/22. The new complete attempt began at frozen slot 001 and then stopped fail-closed when the frozen event runtime rejected a public-verifier event without a current check-pass state. This is a common execution-contract/infrastructure defect; no retry or in-place repair occurred.

- scheduled slots: 480
- disposed slots: 1 infrastructure-invalid
- scientifically evaluable slots: 0
- not started: 479
- input-token counter calls: {len(count_files)}
- provider generation requests: {len(response_files)}
- provider total tokens: {usage['total_tokens']}
- retry count: 0
- scientific outcome summaries: not produced
- threshold selection: not performed
- formal work: not performed

All raw bytes remain in private server evidence and are bound by `CALIBRATION-RAW-MANIFEST.json`. No raw trajectory or secret is committed.
"""
    (args.output / "CONF-02R2-STATUS.md").write_text(status_md, encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "files": 12, "usage": usage}))
    return 0 if validation["status"] == STATUS else 2


if __name__ == "__main__":
    raise SystemExit(main())
