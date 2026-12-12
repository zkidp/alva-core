"""CONF-02R5 post-closure aggregation for the frozen 479+1 disposition."""
import argparse
import collections
import hashlib
import importlib.util
import json
import statistics
import zipfile
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/srv/alva/execution/conf-02r5-v5")
FROZEN = BASE / "frozen"
PRIVATE = Path("/srv/alva/execution/conf-02r4-ir08-v5/private-qualified")
AGGREGATE = "74164640b72906ad944896ba370da6e03984103aa20ec72c997a86e575c9c7d5"
SCHEDULE = "51be7dcef7cc6aa17633c68ffae23993cd8b09e3a12a7b5de9825caf1f298cc8"
BINARY = "d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad"
STATUS = "CONF_02R5_CALIBRATION_COMPLETE_FROZEN"
INVALID_SLOT = 62


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha_bytes(value):
    return hashlib.sha256(value).hexdigest()


def sha_file(path):
    return sha_bytes(path.read_bytes())


def load(path):
    return json.loads(path.read_bytes())


def now():
    return datetime.now(timezone.utc).isoformat()


def write(output, name, value):
    with (output / name).open("xb") as handle:
        handle.write(canonical(value) + b"\n")


def import_frozen_analysis():
    path = BASE / "freeze_results.py"
    spec = importlib.util.spec_from_file_location("conf02r5_frozen_analysis", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def archive_ok(root):
    manifest = load(root / "ARCHIVE-MANIFEST.json")
    return (
        all(sha_file(root / name) == expected for name, expected in manifest["files"].items())
        and sha_bytes(canonical(manifest["files"])) == manifest["aggregate_sha256"]
    )


def tree_summary(root):
    rows = []
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        rows.append({
            "path": path.relative_to(root).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha_file(path),
        })
    return {
        "files": len(rows),
        "bytes": sum(row["bytes"] for row in rows),
        "aggregate_sha256": sha_bytes(canonical(rows)),
    }


def usage(root):
    fields = ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")
    known = {field: 0 for field in fields}
    missing_by_field = {field: 0 for field in fields}
    missing_receipts = 0
    receipts = 0
    for path in sorted((root / "requests").glob("*.response.lifecycle.json")):
        receipts += 1
        receipt = load(path).get("receipt", {})
        row = receipt.get("usage")
        if not isinstance(row, dict):
            missing_receipts += 1
            for field in fields:
                missing_by_field[field] += 1
            continue
        values = {
            "input_tokens": row.get("input_tokens"),
            "cached_input_tokens": (row.get("input_tokens_details") or {}).get("cached_tokens")
            if isinstance(row.get("input_tokens_details") or {}, dict) else None,
            "output_tokens": row.get("output_tokens"),
            "total_tokens": row.get("total_tokens"),
        }
        for field, value in values.items():
            if isinstance(value, int):
                known[field] += value
            else:
                missing_by_field[field] += 1
    return {
        "known": known,
        "missing_usage_receipts": missing_receipts,
        "missing_by_field": missing_by_field,
        "lifecycle_receipts": receipts,
    }


def scientific_row(schedule_row, slot_root, frozen_analysis):
    assert archive_ok(slot_root), schedule_row["slot"]
    identity = load(slot_root / "identity.json")
    result = load(slot_root / "result.json")
    assert all(identity[key] == schedule_row[key] for key in ("slot", "template_id", "replicate", "arm"))
    slot_usage = usage(slot_root)
    const = frozen_analysis.eligibility(result["events"], "CONST")
    behav = frozen_analysis.eligibility(result["events"], "BEHAV")
    return {
        **schedule_row,
        "execution_disposition": "SCIENTIFIC_ARCHIVE",
        "scientifically_evaluable": True,
        "scientific_outcome": "END_TO_END_CORRECT" if result["end_to_end_correct"] else "NONCOMPLETION",
        "terminal": result["terminal"],
        "classification": result["classification"],
        "correctness": int(bool(result["end_to_end_correct"])),
        "end_to_end_correct": bool(result["end_to_end_correct"]),
        "infrastructure_reason": None,
        "audit_subtype": result.get("audit_subtype"),
        "correctness_denominator_included": result["correctness_denominator_included"],
        "generation_attempts": result["generation_attempt_count"],
        "provider_cost_telemetry_missing": result["provider_cost_telemetry_missing"],
        "known_provider_total_tokens": result["known_provider_total_tokens"],
        "provider_total_tokens": result["provider_total_tokens"],
        "usage": slot_usage,
        "event_count": len(result["events"]),
        "accepted_mutations": sum(event["kind"] == "accepted_mutation" for event in result["events"]),
        "public_check_pass_seen": any(
            event["kind"] == "public_check" and event.get("authoritative") and event["status"] == "PASS"
            for event in result["events"]
        ),
        "public_verifier_pass_seen": any(
            event["kind"] == "public_verify" and event.get("authoritative") and event["status"] == "PASS"
            for event in result["events"]
        ),
        "support_deliveries": sum(event["kind"] == "support" and event.get("delivered") for event in result["events"]),
        "const_eligibility": const,
        "behav_eligibility": behav,
        "archive_aggregate_sha256": load(slot_root / "ARCHIVE-MANIFEST.json")["aggregate_sha256"],
    }


def invalid_row(schedule_row):
    assert schedule_row == {
        "slot": 62,
        "template_id": "CONF-CAL5-C-EXPORT-01",
        "arm": "BEHAV_SUPPORT",
        "replicate": 1,
        "arm_order": schedule_row["arm_order"],
    }
    hold = load(BASE / "raw" / "062" / "INFRASTRUCTURE-HOLD.json")
    terminal = load(BASE / "EXECUTION-TERMINAL.json")
    assert terminal["status"] == "HOLD_CONF_02R5_EXECUTION" and terminal["slot"] == 62
    return {
        **schedule_row,
        "execution_disposition": "INFRASTRUCTURE_INVALID",
        "scientifically_evaluable": False,
        "scientific_outcome": None,
        "terminal": None,
        "classification": None,
        "correctness": None,
        "end_to_end_correct": None,
        "infrastructure_reason": {
            "status": terminal["status"],
            "error_type": terminal["error_type"],
            "message": terminal["message"],
            "slot_archive_status": hold.get("status"),
        },
        "audit_subtype": None,
        "correctness_denominator_included": False,
        "archive_aggregate_sha256": None,
    }


def summarize(spec, frozen_analysis):
    rows = []
    scientific = []
    for schedule_row in spec["schedule"]:
        if schedule_row["slot"] == INVALID_SLOT:
            row = invalid_row(schedule_row)
        else:
            row = scientific_row(schedule_row, BASE / "raw" / f'{schedule_row["slot"]:03d}', frozen_analysis)
            scientific.append(row)
        rows.append(row)
    return rows, scientific


def support_summary(rows, key):
    eligibility_rows = [row[key] for row in rows]
    headroom = [row["minimum_headroom"] if row["eligible"] else 0.0 for row in eligibility_rows]
    known_headroom = [value for value in headroom if value is not None]
    missing = sum(value is None for value in headroom)
    return {
        "eligible_count": sum(row["eligible"] for row in eligibility_rows),
        "eligible_share": sum(row["eligible"] for row in eligibility_rows) / len(rows),
        "first_event_ordinals": [row["event_ordinal"] for row in eligibility_rows if row["eligible"]],
        "first_request_ordinals": [row["request_ordinal"] for row in eligibility_rows if row["eligible"]],
        "remaining_request_fractions": [row["remaining_request_fraction"] for row in eligibility_rows if row["eligible"]],
        "remaining_token_fractions": [row["remaining_token_fraction"] for row in eligibility_rows if row["eligible"]],
        "minimum_headroom_values": headroom,
        "frozen_minimum_headroom_statistic": "MEDIAN_OF_ELIGIBLE_HEADROOM_WITH_NONELIGIBLE_ZERO",
        "median_headroom": statistics.median(known_headroom) if not missing else None,
        "missing_headroom_count": missing,
    }


def ctrl_metric(scientific, template_id):
    rows = [row for row in scientific if row["template_id"] == template_id and row["arm"] == "CTRL"]
    assert len(rows) == 20
    counts = collections.Counter(row["classification"] for row in rows)
    successes = counts["END_TO_END_CORRECT"]
    failures = len(rows) - successes
    open_counts = {
        "CONSTRUCTION_OPEN": counts["CONSTRUCTION_OPEN"],
        "BEHAVIORAL_OPEN": counts["BEHAVIORAL_OPEN"],
        "OTHER_OPEN": counts["OTHER_OPEN"],
    }
    ordered = sorted(open_counts.items(), key=lambda item: (-item[1], item[0]))
    dominant_count = ordered[0][1]
    dominant_states = [name for name, count in ordered if count == dominant_count]
    competing_count = ordered[len(dominant_states)][1] if len(dominant_states) < len(ordered) else dominant_count
    return {
        "template_id": template_id,
        "ctrl_runs": len(rows),
        "successes": successes,
        "failures": failures,
        "strong_baseline_success": successes / len(rows),
        "state_counts": {
            key: counts[key]
            for key in ("END_TO_END_CORRECT", "CONSTRUCTION_OPEN", "BEHAVIORAL_OPEN", "OTHER_OPEN")
        },
        "dominant_open_states": dominant_states,
        "dominant_open_state_share": dominant_count / failures if failures else None,
        "competing_open_state_share": competing_count / failures if failures else None,
        "construction_closure_frequency": sum(row["public_check_pass_seen"] for row in rows) / len(rows),
        "construction_open_frequency": counts["CONSTRUCTION_OPEN"] / len(rows),
        "behavioral_open_frequency": counts["BEHAVIORAL_OPEN"] / len(rows),
        "prompt_policy_rejected": sum(row["terminal"] == "PROVIDER_PROMPT_REJECTED" for row in rows),
        "const_support_eligibility": support_summary(rows, "const_eligibility"),
        "behav_support_eligibility": support_summary(rows, "behav_eligibility"),
    }


def threshold_grid(metrics, frozen_analysis):
    rows = frozen_analysis.threshold_grid(metrics)
    for row in rows:
        rejected = []
        for template in row["template_checks"]:
            c_reasons = [name for name, passed in template["C"]["checks"].items() if not passed]
            b_reasons = [name for name, passed in template["B"]["checks"].items() if not passed]
            if c_reasons or b_reasons:
                rejected.append({
                    "template_id": template["template_id"],
                    "C_rejection_reasons": c_reasons,
                    "B_rejection_reasons": b_reasons,
                })
        c_yield = row["qualified_counts"]["C"]
        b_yield = row["qualified_counts"]["B"]
        row["rejected_templates"] = rejected
        row["C_yield"] = c_yield
        row["B_yield"] = b_yield
        row["balance"] = {"absolute_difference": abs(c_yield - b_yield), "minimum_yield": min(c_yield, b_yield)}
    return rows


def cells(scientific, template_ids):
    output = []
    for template_id in template_ids:
        template_rows = [row for row in scientific if row["template_id"] == template_id]
        arm_cells = {}
        for arm in ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT"):
            arm_rows = [row for row in template_rows if row["arm"] == arm]
            successes = sum(row["correctness"] for row in arm_rows)
            arm_cells[arm] = {
                "n": len(arm_rows),
                "successes": successes,
                "failures": len(arm_rows) - successes,
                "success_rate": successes / len(arm_rows) if arm_rows else None,
            }
        replicates = []
        differences = []
        incomplete = []
        for replicate in range(1, 21):
            found = {row["arm"]: row for row in template_rows if row["replicate"] == replicate}
            complete = set(found) == {"CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT"}
            outcomes = {arm: found[arm]["correctness"] if arm in found else None for arm in ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT")}
            difference = outcomes["CONST_SUPPORT"] - outcomes["BEHAV_SUPPORT"] if complete else None
            replicates.append({"replicate": replicate, "complete": complete, "outcomes": outcomes, "const_minus_behav": difference})
            if complete:
                differences.append(difference)
            else:
                incomplete.append({"replicate": replicate, "missing_arms": sorted(set(("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT")) - set(found))})
        counts = collections.Counter(differences)
        output.append({
            "template_id": template_id,
            "arm_cells": arm_cells,
            "replicates": replicates,
            "complete_pair_n": len(differences),
            "structurally_incomplete_pairs": incomplete,
            "paired_difference_counts": {"minus_one": counts[-1], "zero": counts[0], "plus_one": counts[1]},
            "mean_const_minus_behav": sum(differences) / len(differences) if differences else None,
        })
    return output


def prompt_policy_report(scientific, template_ids):
    cells_output = []
    rows = []
    for template_id in template_ids:
        for arm in ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT"):
            cell = [row for row in scientific if row["template_id"] == template_id and row["arm"] == arm]
            rejected = [row for row in cell if row["terminal"] == "PROVIDER_PROMPT_REJECTED"]
            cells_output.append({
                "template_id": template_id,
                "arm": arm,
                "n": len(cell),
                "count": len(rejected),
                "rate": len(rejected) / len(cell) if cell else None,
            })
            rows.extend({
                "slot": row["slot"], "template_id": template_id, "arm": arm,
                "replicate": row["replicate"], "usage_missing": row["provider_cost_telemetry_missing"],
            } for row in rejected)
    return rows, cells_output


def provider_accounting(scientific):
    known = {field: 0 for field in ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")}
    missing_by_field = {field: 0 for field in known}
    missing_receipts = 0
    lifecycle_receipts = 0
    for row in scientific:
        item = row["usage"]
        lifecycle_receipts += item["lifecycle_receipts"]
        missing_receipts += item["missing_usage_receipts"]
        for field in known:
            known[field] += item["known"][field]
            missing_by_field[field] += item["missing_by_field"][field]
    invalid_usage = usage(BASE / "raw" / "062")
    for field in known:
        known[field] += invalid_usage["known"][field]
        missing_by_field[field] += invalid_usage["missing_by_field"][field]
    missing_receipts += invalid_usage["missing_usage_receipts"]
    lifecycle_receipts += invalid_usage["lifecycle_receipts"]

    starts = [load(path) for path in sorted((BASE / "transport").glob("*.start.json"))]
    receipts = [load(path) for path in sorted((BASE / "transport").glob("*.receipt.json"))]
    receipt_stems = {path.name.split(".")[0] for path in (BASE / "transport").glob("*.receipt.json")}
    missing_transport = []
    for path in sorted((BASE / "transport").glob("*.start.json")):
        stem = path.name.split(".")[0]
        if stem not in receipt_stems:
            row = load(path)
            missing_transport.append({"transport_ordinal": int(stem), "slot": row["slot"], "kind": row["kind"]})
    return {
        "input_token_calls": sum(row["kind"] == "input_token" for row in starts),
        "generation_attempts": sum(row["kind"] == "generation" for row in starts),
        "transport_receipts": len(receipts),
        "generation_receipts": sum(row["kind"] == "generation" for row in receipts),
        "known_provider_tokens": known,
        "missing_usage_receipts": missing_receipts,
        "missing_token_fields": missing_by_field,
        "lifecycle_receipts": lifecycle_receipts,
        "transport_attempts_without_receipt": missing_transport,
        "infrastructure_invalid_known_tokens_included": True,
        "missing_values_imputed_as_zero": False,
    }


def raw_manifest(output):
    paths = []
    for path in sorted(item for item in BASE.rglob("*") if item.is_file()):
        if output in path.parents or path.name == "CALIBRATION-RAW.zip":
            continue
        paths.append({"path": path.relative_to(BASE).as_posix(), "bytes": path.stat().st_size, "sha256": sha_file(path)})
    return {
        "status": "FROZEN",
        "private_storage": True,
        "raw_files": paths,
        "raw_file_count": len(paths),
        "aggregate_sha256": sha_bytes(canonical(paths)),
        "raw_trajectory_committed": False,
    }


def main(output):
    output.mkdir(parents=True, exist_ok=False)
    frozen_analysis = import_frozen_analysis()
    original_terminal = load(BASE / "EXECUTION-TERMINAL.json")
    resume_terminal = load(BASE / "RESUME-TERMINAL-01.json")
    assert original_terminal["status"] == "HOLD_CONF_02R5_EXECUTION" and original_terminal["slot"] == INVALID_SLOT
    assert resume_terminal["status"] == "SCHEDULE_TAIL_063_480_CLOSED_WITH_SLOT_062_INFRASTRUCTURE_INVALID"
    assert resume_terminal["closed_scientific_slots"] == 479 and resume_terminal["scheduled_positions_accounted"] == 480

    spec = load(FROZEN / "CALIBRATION-V5-EXECUTION-SPEC.json")
    assert sha_bytes(canonical(spec["schedule"])) == SCHEDULE
    private = load(PRIVATE / "PRIVATE-MANIFEST.json")
    private_body = dict(private)
    private_body.pop("aggregate_private_manifest_sha256")
    assert sha_bytes(canonical(private_body)) == private["aggregate_private_manifest_sha256"] == AGGREGATE

    dispositions, scientific = summarize(spec, frozen_analysis)
    assert len(dispositions) == 480 and len(scientific) == 479
    invalid = [row for row in dispositions if not row["scientifically_evaluable"]]
    assert len(invalid) == 1 and invalid[0]["slot"] == INVALID_SLOT
    template_ids = [row["template_id"] for row in private["packages"]]
    metrics = [ctrl_metric(scientific, template_id) for template_id in template_ids]
    grid = threshold_grid(metrics, frozen_analysis)
    three_arm = cells(scientific, template_ids)
    prompt_rows, prompt_cells = prompt_policy_report(scientific, template_ids)
    accounting = provider_accounting(scientific)
    raw = raw_manifest(output)

    counts = {
        "scheduled": 480,
        "positions_disposed": 480,
        "scientifically_evaluable": 479,
        "scientific_archives": 479,
        "infrastructure_invalid": 1,
        "not_started": 0,
        "retry": 0,
        "replacement": 0,
        "prompt_policy_rejected": len(prompt_rows),
    }
    write(output, "CALIBRATION-RAW-MANIFEST.json", raw)
    write(output, "CALIBRATION-SLOT-RESULTS.json", {"status": STATUS, "counts": counts, "slots": dispositions})
    write(output, "CTRL-TEMPLATE-METRICS.json", {
        "status": "FROZEN",
        "classification_source": "CTRL_OUTCOMES_ONLY; no intended-stratum labels used",
        "ctrl_evaluable_total": 160,
        "templates": metrics,
    })
    write(output, "THREE-ARM-CALIBRATION-CELLS.json", {
        "status": "FROZEN_CALIBRATION_ONLY",
        "paired_unit": "template replicate",
        "scientifically_evaluable_only": True,
        "templates": three_arm,
        "confirmatory_evidence": False,
    })
    write(output, "ELIGIBILITY-HEADROOM.json", {
        "status": "FROZEN",
        "definition": "minimum remaining request/token fraction at first authoritative automatic eligibility; noneligible=0",
        "ctrl_only": [
            {"template_id": metric["template_id"], "const": metric["const_support_eligibility"], "behav": metric["behav_support_eligibility"]}
            for metric in metrics
        ],
    })
    write(output, "THRESHOLD-GRID-EVALUATION.json", {
        "status": "FROZEN_COMPLETE_GRID_NOT_SELECTED",
        "grid_count": len(grid),
        "selection_performed": False,
        "power_consulted_for_selection": False,
        "rows": grid,
    })
    incident_tree = tree_summary(BASE / "raw" / "062")
    write(output, "INFRASTRUCTURE-INCIDENTS.json", {
        "status": "FROZEN_ONE_INFRASTRUCTURE_INVALID",
        "infrastructure_invalid_over_scheduled": {"numerator": 1, "denominator": 480},
        "global_hold_resolved_by_additive_tail_resume": True,
        "retry_count": 0,
        "replacement_count": 0,
        "incidents": [{
            "slot": 62,
            "template_id": "CONF-CAL5-C-EXPORT-01",
            "arm": "BEHAV_SUPPORT",
            "replicate": 1,
            "frozen_infrastructure_reason": invalid[0]["infrastructure_reason"],
            "scientifically_evaluable": False,
            "scientific_outcome": None,
            "classification": None,
            "correctness": None,
            "raw_tree": incident_tree,
            "infrastructure_hold_sha256": sha_file(BASE / "raw" / "062" / "INFRASTRUCTURE-HOLD.json"),
            "identity_sha256": sha_file(BASE / "raw" / "062" / "identity.json"),
            "original_execution_terminal_sha256": sha_file(BASE / "EXECUTION-TERMINAL.json"),
        }],
        "affected_cell_denominator": {"template_id": "CONF-CAL5-C-EXPORT-01", "arm": "BEHAV_SUPPORT", "n": 19},
    })
    write(output, "PROMPT-POLICY-REJECTIONS.json", {
        "status": "FROZEN",
        "count": len(prompt_rows),
        "disposition": "ORDINARY_SCIENTIFIC_NONCOMPLETION_OTHER_OPEN_INCLUDED",
        "rows": prompt_rows,
        "cells": prompt_cells,
        "prompt_content_inspected": False,
    })
    write(output, "CALIBRATION-VALIDATION.json", {
        "status": "PASS",
        "schedule_closed": True,
        "schedule_dispositions_480_of_480": True,
        "archive_integrity_479_of_479": True,
        "counts": counts,
        "provider_accounting": accounting,
    })

    component_names = [
        "CALIBRATION-RAW-MANIFEST.json",
        "CALIBRATION-SLOT-RESULTS.json",
        "CALIBRATION-VALIDATION.json",
        "CTRL-TEMPLATE-METRICS.json",
        "THREE-ARM-CALIBRATION-CELLS.json",
        "ELIGIBILITY-HEADROOM.json",
        "THRESHOLD-GRID-EVALUATION.json",
        "INFRASTRUCTURE-INCIDENTS.json",
        "PROMPT-POLICY-REJECTIONS.json",
    ]
    bindings = {
        "private_aggregate_sha256": AGGREGATE,
        "schedule_sha256": SCHEDULE,
        "execution_spec_sha256": sha_file(FROZEN / "CALIBRATION-V5-EXECUTION-SPEC.json"),
        "execution_contract_sha256": sha_file(FROZEN / "EXECUTION-CONTRACT-V5-MANIFEST.json"),
        "core_binary_sha256": BINARY,
        "raw_manifest_aggregate_sha256": raw["aggregate_sha256"],
        "components": {name: sha_file(output / name) for name in component_names},
    }
    write(output, "CONF-03-INPUT-FREEZE.json", {
        "status": "READY_FOR_CONF_03_DECISION_ONLY",
        "counts": counts,
        "bindings": bindings,
        "provider_accounting": accounting,
        "threshold_selected": False,
        "delta_i_selected": False,
        "final_power_decision_run": False,
        "formal_n_c_selected": False,
        "formal_n_b_selected": False,
        "formal_replicate_count_selected": False,
        "formal_tasks_generated": False,
        "formal_execution": False,
    })

    checks = {
        "schedule_positions_480": len(dispositions) == 480,
        "exact_one_disposition_per_position": [row["slot"] for row in dispositions] == list(range(1, 481)),
        "scientifically_evaluable_479": sum(row["scientifically_evaluable"] for row in dispositions) == 479,
        "infrastructure_invalid_one": len(invalid) == 1 and invalid[0]["slot"] == 62,
        "slot_062_null_science": all(invalid[0][key] is None for key in ("scientific_outcome", "terminal", "classification", "correctness")),
        "archive_integrity_479": all(archive_ok(BASE / "raw" / f'{row["slot"]:03d}') for row in scientific),
        "ctrl_total_160": sum(metric["ctrl_runs"] for metric in metrics) == 160,
        "ctrl_each_template_20": len(metrics) == 8 and all(metric["ctrl_runs"] == 20 for metric in metrics),
        "three_arm_expected_denominators": all(
            template["arm_cells"][arm]["n"] == (19 if template["template_id"] == "CONF-CAL5-C-EXPORT-01" and arm == "BEHAV_SUPPORT" else 20)
            for template in three_arm for arm in ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT")
        ),
        "incomplete_pair_exact_slot_062": next(item for item in three_arm if item["template_id"] == "CONF-CAL5-C-EXPORT-01")["structurally_incomplete_pairs"]
        == [{"replicate": 1, "missing_arms": ["BEHAV_SUPPORT"]}],
        "prompt_rejections_scientific_other_open": all(
            row["classification"] == "OTHER_OPEN" and row["audit_subtype"] == "PROVIDER_PROMPT_REJECTED" and row["correctness"] == 0
            for row in scientific if row["terminal"] == "PROVIDER_PROMPT_REJECTED"
        ),
        "complete_threshold_grid_243": len(grid) == 243,
        "threshold_not_selected": True,
        "delta_not_selected": True,
        "power_not_run": True,
        "formal_n_not_selected": True,
        "formal_tasks_not_generated": True,
        "retry_zero": counts["retry"] == 0,
        "replacement_zero": counts["replacement"] == 0,
        "schedule_hash_unchanged": sha_bytes(canonical(spec["schedule"])) == SCHEDULE,
        "private_aggregate_unchanged": private["aggregate_private_manifest_sha256"] == AGGREGATE,
        "missing_usage_not_imputed": accounting["missing_values_imputed_as_zero"] is False,
        "secret_not_persisted_in_outputs": not any(
            b"sk-" in path.read_bytes() for path in output.iterdir() if path.is_file()
        ),
    }
    write(output, "VALIDATION.json", {
        "status": STATUS if all(checks.values()) else "HOLD_CONF_02R5_RESULT_FREEZE_VALIDATION",
        "checks": checks,
        "failure_count": sum(not value for value in checks.values()),
        "counts": counts,
        "provider_accounting": accounting,
        "model_generation_calls_during_aggregation": 0,
        "input_token_calls_during_aggregation": 0,
        "frozen_at": now(),
    })

    status_text = f"""# CONF-02R5 status

`{STATUS}`

- scheduled positions: 480
- scientifically evaluable archives: 479
- infrastructure-invalid positions: 1 (slot 062; not retried, replaced, imputed, or scientifically classified)
- CTRL evaluable: 160 (20 for each of 8 templates)
- exact prompt-policy rejected scientific observations: {len(prompt_rows)}
- input-token calls / generation attempts: {accounting['input_token_calls']} / {accounting['generation_attempts']}
- known provider tokens (input/cached/output/total): {accounting['known_provider_tokens']['input_tokens']} / {accounting['known_provider_tokens']['cached_input_tokens']} / {accounting['known_provider_tokens']['output_tokens']} / {accounting['known_provider_tokens']['total_tokens']}
- missing-usage receipts / retries / replacements: {accounting['missing_usage_receipts']} / 0 / 0

V5 private aggregate, execution contract, and schedule remain exact. All results
are calibration-only. No threshold, delta, power decision, formal sample size,
formal replicate count, or formal task was selected or generated. Return the
complete frozen bundle to CONF-03.
"""
    (output / "CONF-02R5-STATUS.md").write_text(status_text, encoding="utf-8", newline="\n")

    archive_path = BASE / "CALIBRATION-RAW.zip"
    with zipfile.ZipFile(archive_path, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for row in raw["raw_files"]:
            archive.write(BASE / row["path"], row["path"])
    write(output, "PRIVATE-ARCHIVE-BINDING.json", {
        "path": str(archive_path),
        "sha256": sha_file(archive_path),
        "bytes": archive_path.stat().st_size,
        "raw_manifest_aggregate_sha256": raw["aggregate_sha256"],
    })
    output_hashes = {path.name: sha_file(path) for path in sorted(output.iterdir()) if path.is_file()}
    write(output, "OUTPUT-FREEZE.json", {"status": "FROZEN", "artifacts": output_hashes, "self_hash": "EXCLUDED"})
    print(json.dumps({
        "status": STATUS,
        **counts,
        "ctrl_evaluable": 160,
        "input_token_calls": accounting["input_token_calls"],
        "generation_attempts": accounting["generation_attempts"],
        "known_provider_tokens": accounting["known_provider_tokens"],
        "missing_usage_receipts": accounting["missing_usage_receipts"],
    }, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    main(arguments.output)
