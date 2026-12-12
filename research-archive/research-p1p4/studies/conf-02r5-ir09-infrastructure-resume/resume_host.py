"""Additive CONF-02R5 tail runner after the preserved slot-062 infrastructure HOLD."""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_BASE = Path("/srv/alva/execution/conf-02r5-v5")
AUTHORIZATION = "AUTHORIZED_ADDITIVE_INFRASTRUCTURE_RESUME"
ORIGINAL_HOST_SHA256 = "241a87642b46fe0e25f4ca967469182becb629d74def159d4a579838b24e2109"
ORIGINAL_TERMINAL_SHA256 = "7f53b25083e2c71cc70fdb609935c0da74641492a5868ba8574e1b94a7736366"
CLOSED_MANIFEST_AGGREGATE_SHA256 = "c79be299d05a8915e935b0ee99d3d94f5d56098140b517cee2839c885bbc434c"
SLOT_062_TREE_SHA256 = "31cf830679b8c9a5ae409ca356015803f6315f29e16b24221a46a96821d63003"
PROGRESS_TREE_SHA256 = "9536ae350c5c76a094365ac22f7fbc037afdf1d0d169b4a11626ac4fbea6baae"
TRANSPORT_TREE_SHA256 = "5712af32f881bc0551868f0830c48e918af6e45e54131d6d95d8ef25a0339f0f"
FROZEN_TREE_SHA256 = "cdf4a87e8159c037945cb062918ae7d9613e24a2a092e853cfe2d9614aae9221"
RUN_LOG_SHA256 = "6c77e84044351e7b48746672359a8a432cc62f522c31bec709aafbaa77075878"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha256_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_summary(root):
    rows = []
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        rows.append({
            "path": path.relative_to(root).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        })
    return {
        "files": len(rows),
        "bytes": sum(row["bytes"] for row in rows),
        "aggregate_sha256": hashlib.sha256(canonical(rows)).hexdigest(),
    }


def load(path):
    return json.loads(path.read_bytes())


def write_once(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(canonical(value) + b"\n")


def now():
    return datetime.now(timezone.utc).isoformat()


def import_original_host(base):
    path = base / "execution_host.py"
    spec = importlib.util.spec_from_file_location("conf02r5_original_execution_host", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_boundary(base):
    original = import_original_host(base)
    original_preflight, schedule_spec, packages = original.preflight()
    checks = {
        "original_execution_host_unchanged": sha256_file(base / "execution_host.py") == ORIGINAL_HOST_SHA256,
        "original_terminal_unchanged": sha256_file(base / "EXECUTION-TERMINAL.json") == ORIGINAL_TERMINAL_SHA256,
        "original_run_log_unchanged": sha256_file(base / "run.log") == RUN_LOG_SHA256,
        "frozen_tree_unchanged": tree_summary(base / "frozen")["aggregate_sha256"] == FROZEN_TREE_SHA256,
        "original_preflight_except_fresh_root": all(
            value for name, value in original_preflight["checks"].items() if name != "fresh_raw_root"
        ),
        "original_preflight_fresh_root_expected_false": original_preflight["checks"]["fresh_raw_root"] is False,
        "schedule_exact_480": [row["slot"] for row in schedule_spec["schedule"]] == list(range(1, 481)),
        "resume_tail_exact_063_480": [row["slot"] for row in schedule_spec["schedule"][62:]] == list(range(63, 481)),
    }

    terminal = load(base / "EXECUTION-TERMINAL.json")
    checks.update({
        "terminal_status": terminal.get("status") == "HOLD_CONF_02R5_EXECUTION",
        "terminal_slot": terminal.get("slot") == 62,
        "terminal_disposed": terminal.get("disposed") == 61,
        "terminal_error_type": terminal.get("error_type") == "URLError",
        "terminal_retry_zero": terminal.get("retry_count") == 0,
        "raw_dirs_exact_001_062": sorted(path.name for path in (base / "raw").iterdir() if path.is_dir())
        == [f"{slot:03d}" for slot in range(1, 63)],
        "progress_starts_exact_001_062": sorted(path.stem.split(".")[0] for path in (base / "progress").glob("*.start.json"))
        == [f"{slot:03d}" for slot in range(1, 63)],
        "progress_closed_exact_001_061": sorted(path.stem.split(".")[0] for path in (base / "progress").glob("*.closed.json"))
        == [f"{slot:03d}" for slot in range(1, 62)],
        "slot_062_not_closed": not (base / "progress" / "062.closed.json").exists(),
        "slot_062_infrastructure_hold_present": (base / "raw" / "062" / "INFRASTRUCTURE-HOLD.json").is_file(),
        "slot_062_no_archive_manifest": not (base / "raw" / "062" / "ARCHIVE-MANIFEST.json").exists(),
        "progress_tree_incident_boundary": tree_summary(base / "progress")["aggregate_sha256"] == PROGRESS_TREE_SHA256,
        "transport_tree_incident_boundary": tree_summary(base / "transport")["aggregate_sha256"] == TRANSPORT_TREE_SHA256,
        "slot_062_tree_incident_boundary": tree_summary(base / "raw" / "062")["aggregate_sha256"] == SLOT_062_TREE_SHA256,
        "no_prior_resume_preflight": not (base / "RESUME-PREFLIGHT-01.json").exists(),
        "no_prior_resume_terminal": not (base / "RESUME-TERMINAL-01.json").exists(),
        "no_prior_resume_log": not (base / "resume-run-01.log").exists(),
    })

    closed = []
    for slot in range(1, 62):
        archive = base / "raw" / f"{slot:03d}"
        manifest_path = archive / "ARCHIVE-MANIFEST.json"
        manifest = load(manifest_path)
        integrity = all(sha256_file(archive / name) == expected for name, expected in manifest["files"].items())
        closed.append({"slot": slot, "manifest_sha256": sha256_file(manifest_path), "integrity": integrity})
    checks["closed_001_061_archive_integrity"] = all(row["integrity"] for row in closed)
    checks["closed_manifest_aggregate"] = hashlib.sha256(canonical(closed)).hexdigest() == CLOSED_MANIFEST_AGGREGATE_SHA256

    result = {
        "schema": "alva.conf02r5.ir09.resume-preflight.v1",
        "status": "PASS" if all(checks.values()) else "HOLD_CONF_02R5_IR09_RESUME_PREFLIGHT",
        "checks": checks,
        "check_count": len(checks),
        "failure_count": sum(not value for value in checks.values()),
        "closed_scientific_slots": 61,
        "infrastructure_invalid_slots": [62],
        "resume_schedule_start": 63,
        "resume_schedule_end": 480,
        "scientific_outcomes_inspected": 0,
        "model_generation_calls": 0,
        "time": now(),
    }
    return result, schedule_spec, packages, terminal, original


def execute_tail(key, base, preflight, schedule_spec, packages, original_terminal, original):
    frozen = base / "frozen"
    sys.path.insert(0, str(frozen / "implementation"))
    from run_calibration import Provider, execute_slot

    calls = dict(original_terminal["calls"])
    calls["resume_preflight_input_token_calls"] = 0

    class AccountedProvider(Provider):
        def post(self, url, body, timeout):
            kind = "input_token" if url.endswith("/input_tokens") else "generation"
            if kind == "input_token":
                field = "resume_preflight_input_token_calls" if self.slot == 0 else "slot_input_token_calls"
            else:
                field = "generation_requests"
            calls[field] += 1
            ordinal = sum(calls.values())
            stem = base / "transport" / f"{ordinal:07d}"
            write_once(stem.with_suffix(".start.json"), {
                "slot": self.slot, "kind": kind, "request_sha256": hashlib.sha256(canonical(body)).hexdigest(), "time": now()
            })
            status, raw, request_id = super().post(url, body, timeout)
            write_once(stem.with_suffix(".receipt.json"), {
                "slot": self.slot, "kind": kind, "http_status": status, "request_id": request_id,
                "body_sha256": hashlib.sha256(raw).hexdigest(), "body_bytes": len(raw), "time": now(),
            })
            return status, raw, request_id

    provider = AccountedProvider(key)
    provider.slot = 0
    synthetic = {
        "model": "gpt-5.6-luna",
        "reasoning": {"effort": "high"},
        "instructions": "CONF-02R5 IR09 credential validation only; no calibration task.",
        "input": "Synthetic non-calibration token-count probe.",
        "tools": [],
        "tool_choice": "auto",
        "parallel_tool_calls": False,
        "truncation": "disabled",
    }
    try:
        count, receipt = provider.count(synthetic)
        write_once(base / "RESUME-CREDENTIAL-PROBE-01.json", {
            "status": "PASS", "object": "response.input_tokens", "input_tokens_nonnegative": type(count) is int and count >= 0,
            "http_status": receipt["http_status"], "request_id": receipt["request_id"],
            "response_sha256": receipt["response_sha256"], "generation_requests": 0,
            "secret_persisted": False, "time": now(),
        })
    except Exception as exc:
        write_once(base / "RESUME-CREDENTIAL-PROBE-01.json", {
            "status": "HOLD_CONF_02R5_IR09_CREDENTIAL_OR_INPUT_TOKEN_PREFLIGHT",
            "error_type": type(exc).__name__, "generation_requests": 0, "secret_persisted": False, "time": now(),
        })
        write_once(base / "RESUME-TERMINAL-01.json", {
            "status": "HOLD_CONF_02R5_IR09_CREDENTIAL_OR_INPUT_TOKEN_PREFLIGHT",
            "closed_scientific_slots": 61, "infrastructure_invalid_slots": [62], "calls": calls,
            "retry_count": 0, "time": now(),
        })
        return

    disposed_total = 61
    for row in schedule_spec["schedule"][62:]:
        provider.slot = row["slot"]
        write_once(base / "progress" / f'{row["slot"]:03d}.start.json', {"slot": row["slot"], "resume": 1, "time": now()})
        try:
            execute_slot(packages[row["template_id"]], row, original.BINARY, base / "raw", provider)
            archive = base / "raw" / f'{row["slot"]:03d}'
            manifest = load(archive / "ARCHIVE-MANIFEST.json")
            if not all(sha256_file(archive / name) == expected for name, expected in manifest["files"].items()):
                raise RuntimeError("ARCHIVE_HASH_MISMATCH")
            disposed_total += 1
            write_once(base / "progress" / f'{row["slot"]:03d}.closed.json', {
                "slot": row["slot"], "disposed_total": disposed_total, "archive_integrity": "PASS",
                "resume": 1, "calls": dict(calls), "time": now(),
            })
        except Exception as exc:
            write_once(base / "RESUME-TERMINAL-01.json", {
                "status": "HOLD_CONF_02R5_IR09_RESUME_EXECUTION", "slot": row["slot"],
                "closed_scientific_slots": disposed_total, "infrastructure_invalid_slots": [62],
                "error_type": type(exc).__name__, "message": str(exc), "calls": calls,
                "retry_count": 0, "time": now(),
            })
            print(json.dumps({"status": "HOLD", "slot": row["slot"], "disposed_total": disposed_total, "error_type": type(exc).__name__}), flush=True)
            return

    write_once(base / "RESUME-TERMINAL-01.json", {
        "status": "SCHEDULE_TAIL_063_480_CLOSED_WITH_SLOT_062_INFRASTRUCTURE_INVALID",
        "closed_scientific_slots": disposed_total, "infrastructure_invalid_slots": [62],
        "scheduled_positions_accounted": 480, "calls": calls, "retry_count": 0, "time": now(),
    })
    print("SCHEDULE_TAIL_063_480_CLOSED_WITH_SLOT_062_INFRASTRUCTURE_INVALID", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--execution-root", type=Path, default=DEFAULT_BASE)
    parser.add_argument("--authorization", default="")
    parser.add_argument("--start", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    result, schedule_spec, packages, terminal, original = validate_boundary(args.execution_root)
    if not args.start:
        print(json.dumps(result, sort_keys=True))
        raise SystemExit(0 if result["status"] == "PASS" else 2)
    if args.authorization != AUTHORIZATION:
        raise SystemExit("missing exact resume authorization")
    key = sys.stdin.readline().strip()
    result["credential_present"] = bool(key)
    result["authorization"] = args.authorization
    write_once(args.execution_root / "RESUME-PREFLIGHT-01.json", result)
    if result["status"] != "PASS" or not key:
        write_once(args.execution_root / "RESUME-TERMINAL-01.json", {
            "status": "HOLD_CONF_02R5_IR09_RESUME_PREFLIGHT", "closed_scientific_slots": 61,
            "infrastructure_invalid_slots": [62], "generation_requests": 0, "time": now(),
        })
        raise SystemExit(2)
    pid = os.fork()
    if pid:
        print(json.dumps({"pid": pid, "state": "LAUNCHED", "preflight_checks": result["check_count"], "start_slot": 63}))
        raise SystemExit(0)
    os.setsid()
    log = os.open(str(args.execution_root / "resume-run-01.log"), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    null = os.open("/dev/null", os.O_RDONLY)
    os.dup2(null, 0)
    os.dup2(log, 1)
    os.dup2(log, 2)
    try:
        execute_tail(key, args.execution_root, result, schedule_spec, packages, terminal, original)
    finally:
        key = None


if __name__ == "__main__":
    main()
