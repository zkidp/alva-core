from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import tempfile
import zipfile
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
EFF = REPO / "studies" / "alva-eff-01-mechanical-budget-transfer"
SYNTH = REPO / "studies" / "alva-synth-02-mechanical-budget-transfer"
PRIVATE = REPO.parent / "_private" / "alva-eff-01"
ARCHIVE = PRIVATE / "ALVA-EFF-01-RAW-EVIDENCE.zip"
ARCHIVE_SHA256 = "33e8fcf7cbedac9667040b3700853642b873ffdf3f57bfbf010a6a30262546f1"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


ANALYZE = load_module("eco00_synth02", SYNTH / "analyze.py")
ADAPTER = load_module("eco00_eff_adapter", EFF / "live_change_signature_adapter.py")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def category(flags: set[str]) -> str:
    substantive = flags & {"mechanical", "semantic", "verification", "recovery"}
    if len(substantive) > 1:
        return "MIXED_REQUEST"
    if "mechanical" in flags:
        return "MECHANICAL_EDIT_REQUEST"
    if "semantic" in flags:
        return "SEMANTIC_EDIT_REQUEST"
    if "recovery" in flags:
        return "RECOVERY_REQUEST"
    if "verification" in flags:
        return "VERIFICATION_REQUEST"
    return "DISCOVERY_REQUEST"


def replay_once() -> dict:
    if sha256(ARCHIVE) != ARCHIVE_SHA256:
        raise RuntimeError("EFF01_ARCHIVE_HASH_MISMATCH")
    schedule = json.loads((EFF / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    frozen = {
        (row["task_id"], row["arm"]): row
        for row in json.loads((EFF / "SLOT-RESULTS.json").read_text(encoding="utf-8"))["rows"]
    }
    rows = []
    with zipfile.ZipFile(ARCHIVE) as archive:
        names = set(archive.namelist())
        for position in schedule:
            slot = position["slot"]
            task_id = position["task_id"]
            arm = position["arm"]
            prefix = f"evidence/slot-{slot:02}-{task_id}-{arm}/"
            summary = json.loads(archive.read(prefix + "summary.json"))
            task = PRIVATE / "tasks" / task_id
            with tempfile.TemporaryDirectory(prefix="eco00-classifier-") as temp:
                work = Path(temp) / "work"
                shutil.copytree(task / "baseline", work)
                request_rows = []
                for ordinal in range(1, summary["metrics"]["generation_requests"] + 1):
                    records = sorted(
                        name for name in names
                        if name.startswith(prefix + f"tool-{ordinal:02}-") and name.endswith(".json")
                    )
                    flags: set[str] = set()
                    accepted_mutations = 0
                    for name in records:
                        record = json.loads(archive.read(name))
                        call_name = record["call"]["name"]
                        arguments = json.loads(record["call"].get("arguments") or "{}")
                        response = record["response"]
                        if call_name in {"revision", "read", "search", "diff_bounded"}:
                            flags.add("discovery")
                        if call_name in {"check", "test", "finish"}:
                            flags.add("verification")
                        error = response.get("error") if isinstance(response, dict) else None
                        code = error.get("code") if isinstance(error, dict) else None
                        if code in {"STALE_REVISION", "STALE_BASE", "CONFLICT"}:
                            flags.add("recovery")
                        if call_name == "change_signature" and response.get("ok"):
                            before = ANALYZE.mechanical(work, task / "reference")
                            result = ADAPTER.apply_change_signature(
                                work,
                                arguments["base_revision"],
                                arguments["target_entity"],
                                arguments["new_parameter_name"],
                                arguments["new_parameter_type"],
                            )
                            if not result.get("ok") or result.get("revision") != response.get("revision"):
                                raise RuntimeError(f"OPERATOR_REPLAY_MISMATCH:{slot}:{ordinal}")
                            after = ANALYZE.mechanical(work, task / "reference")
                            if set(before["missing"]) != set(after["missing"]):
                                flags.add("mechanical")
                            accepted_mutations += 1
                        if call_name == "edit_exact" and response.get("accepted_mutation"):
                            target = work / arguments["path"]
                            text = target.read_text(encoding="utf-8")
                            if text.count(arguments["old"]) != 1:
                                raise RuntimeError(f"EDIT_REPLAY_MISMATCH:{slot}:{ordinal}")
                            before_mechanical = ANALYZE.mechanical(work, task / "reference")
                            before_semantic = ANALYZE.semantic_fingerprint(text)
                            new_text = text.replace(arguments["old"], arguments["new"], 1)
                            target.write_text(new_text, encoding="utf-8", newline="")
                            after_mechanical = ANALYZE.mechanical(work, task / "reference")
                            after_semantic = ANALYZE.semantic_fingerprint(new_text)
                            if set(before_mechanical["missing"]) != set(after_mechanical["missing"]):
                                flags.add("mechanical")
                            if before_semantic != after_semantic:
                                flags.add("semantic")
                            accepted_mutations += 1
                    label = category(flags)
                    request_rows.append({
                        "ordinal": ordinal,
                        "classification": label,
                        "counts_primary": "mechanical" in flags,
                        "accepted_mutations": accepted_mutations,
                    })
                final_revision = ADAPTER.revision(work)
                if final_revision != summary["final_revision"]:
                    raise RuntimeError(f"FINAL_REVISION_MISMATCH:{slot}")
            derived = sum(row["counts_primary"] for row in request_rows)
            expected = frozen[(task_id, arm)]["mechanical_edit_request_count"]
            rows.append({
                "slot": slot,
                "task_id": task_id,
                "arm": arm,
                "generation_requests": len(request_rows),
                "derived_mechanical_edit_request_count": derived,
                "frozen_mechanical_edit_request_count": expected,
                "match": derived == expected,
                "classification_counts": dict(sorted(Counter(row["classification"] for row in request_rows).items())),
                "request_classification_sha256": hashlib.sha256(canonical(request_rows)).hexdigest(),
            })
    return {
        "schema": "alva.eco-00.primary-classifier-replay.v1",
        "archive_sha256": ARCHIVE_SHA256,
        "scheduled_slots": len(schedule),
        "matched_slots": sum(row["match"] for row in rows),
        "replay_accuracy": sum(row["match"] for row in rows) / len(rows),
        "rows": rows,
    }


def main() -> None:
    first = replay_once()
    second = replay_once()
    first_hash = hashlib.sha256(canonical(first)).hexdigest()
    second_hash = hashlib.sha256(canonical(second)).hexdigest()
    output = {
        "schema": "alva.eco-00.primary-classifier-validation.v1",
        "status": "PASS" if first["replay_accuracy"] == 1.0 and first_hash == second_hash else "FAIL",
        "historical_study": "ALVA-EFF-01",
        "historical_archive_sha256": ARCHIVE_SHA256,
        "scheduled_slots": first["scheduled_slots"],
        "matched_slots": first["matched_slots"],
        "replay_accuracy": first["replay_accuracy"],
        "deterministic_replay": first_hash == second_hash,
        "first_replay_sha256": first_hash,
        "second_replay_sha256": second_hash,
        "primary_count_rule": "A provider generation request counts once iff at least one dispatched accepted mutation changes the pre-frozen mechanical propagation obligation set.",
        "mixed_request_primary_counted_if_mechanical": True,
        "precedence": ["MIXED_REQUEST", "MECHANICAL_EDIT_REQUEST", "SEMANTIC_EDIT_REQUEST", "RECOVERY_REQUEST", "VERIFICATION_REQUEST", "DISCOVERY_REQUEST"],
        "rows": first["rows"],
        "provider_generation_calls": 0,
        "input_token_calls": 0,
    }
    (HERE / "PRIMARY-CLASSIFIER-VALIDATION.json").write_text(
        json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    if output["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
