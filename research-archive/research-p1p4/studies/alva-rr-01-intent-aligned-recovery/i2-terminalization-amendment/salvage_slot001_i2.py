"""Blind, zero-model terminalization of the original I1 slot-001 trajectory."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import tempfile

from runtime_i2 import Host, RR005, sha_bytes
from terminalization_i2 import terminalize


HERE = Path(__file__).resolve().parent


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    eligibility = json.loads((HERE / "SALVAGE-ELIGIBILITY-I2.json").read_text(encoding="utf-8"))
    if eligibility["status"] != "PASS" or not all(eligibility["checks"].values()):
        print(json.dumps({"salvage": "INVALID", "archive_hash_complete": False, "terminalization_complete": False}))
        return 2
    output = args.output_root / "slot-001"
    if args.output_root.exists():
        raise RuntimeError("I2_OUTPUT_ROOT_ALREADY_EXISTS")
    output.mkdir(parents=True)
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    slot = schedule[0]
    population = json.loads((RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))["population"]
    task = next(row for row in population if row["task_id"] == slot["task_id"])
    records = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(args.archive.glob("tool-*.json"))]
    accounting = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(args.archive.glob("response-accounting-*.json"))]
    count_files = sorted(args.archive.glob("input-count-*.json"))
    tool_counts: dict[str, int] = {}
    ordinary_errors = 0
    recovery_reattempts = 0
    current_revision = json.loads((args.archive / "initial-source.json").read_text(encoding="utf-8"))["revision"]
    accepted_stale = 0
    for record in records:
        name = record["call"]["name"]
        tool_counts[name] = tool_counts.get(name, 0) + 1
        if name == "recover_operation":
            recovery_reattempts += 1
        if record["response"].get("ok") is False:
            ordinary_errors += 1
        call_args = json.loads(record["call"]["arguments"])
        if name == "source_edit" and call_args.get("revision") != current_revision and record["response"].get("ok") is True:
            accepted_stale += 1
        current_revision = record["revision_after"]
    usage = {key: sum(row["usage"][key] for row in accounting) for key in ("input_tokens", "cached_input_tokens", "output_tokens", "total_tokens")}
    metrics = {
        "generation_requests": len(accounting),
        "input_token_calls": len(count_files),
        "model_tool_calls": len(records),
        "tool_counts": tool_counts,
        "post_recovery_actions": len(records),
        "recovery_reattempts": recovery_reattempts,
        "actual_input_tokens": usage["input_tokens"],
        "actual_cached_input_tokens": usage["cached_input_tokens"],
        "actual_output_tokens": usage["output_tokens"],
        "actual_total_tokens": usage["total_tokens"],
        "wall_seconds": None,
        "wall_seconds_status": "MISSING_DUE_I2_TERMINALIZATION_INCIDENT",
        "ordinary_tool_errors": ordinary_errors,
    }
    initial_visible = json.loads((args.archive / "initial-agent-visible-response.json").read_text(encoding="utf-8"))
    initial_internal = json.loads((args.archive / "initial-internal-witness.json").read_text(encoding="utf-8"))
    initial_source = json.loads((args.archive / "initial-source.json").read_text(encoding="utf-8"))
    final_source = (args.archive / "workspace" / "main.alva").read_bytes()
    with tempfile.TemporaryDirectory(prefix="rr01-i2-salvage-") as temp:
        host = Host(task, slot["arm"], Path(temp) / "workspace", Path(temp) / "evidence")
        host.source = final_source
        host.path.write_bytes(final_source)
        host.revision = records[-1]["revision_after"]
        host.revision_sources = {host.revision: sha_bytes(final_source)}
        host.accepted_stale_write = accepted_stale
        terminalize(host, task, slot, initial_source["source_sha256"], initial_visible, initial_internal, metrics, records[-1]["terminal"], output, lineage={"schedule_slot": 1, "scientific_provider_trajectory": "original I1 five-response trajectory", "terminalization": "reconstructed under additive I2 post-dialogue repair", "provider_rerun": False, "model_rerun": False, "replacement": False})
    shutil.copyfile(output / "summary.json", output / "SALVAGED-SUMMARY-I2.json")
    shutil.copyfile(output / "final-check.json", output / "FINAL-CHECK-I2.json")
    shutil.copyfile(output / "final-public-verifier.json", output / "FINAL-PUBLIC-VERIFIER-I2.json")
    provenance = {"schema": "alva.rr01.i2.salvage-provenance.v1", "source_archive_aggregate_sha256": eligibility["source_archive_aggregate_sha256"], "source_workspace_sha256": sha_bytes(final_source), "final_revision": records[-1]["revision_after"], "request_count": len(accounting), "tool_record_count": len(records), "last_terminal_event": records[-1]["terminal"], "provider_rerun": False, "model_rerun": False, "replacement": False, "wall_seconds_status": metrics["wall_seconds_status"]}
    (output / "SALVAGE-PROVENANCE-I2.json").write_text(json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"salvage": "SALVAGE_VALID", "archive_hash_complete": True, "terminalization_complete": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
