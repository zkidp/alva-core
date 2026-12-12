#!/usr/bin/env python3
"""00A naturalistic model evaluation runner — SANITIZED REVIEW DRAFT v3
(resume-capable).

This file contains NO API keys and NO private data. It is placed in the
public research repo for protocol-owner review under
NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_REVIEW_PACKET_DRAFT_AUTHORIZED
and the execution-gate repair
NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_EXECUTION_GATE_REPAIR_AUTHORIZED.

Keys and run outputs live in the private execution directory
(default: <repo-parent>/alva-research-private/00a-execution), which this
repo's .gitignore excludes.

The runner is NOT frozen and MUST NOT be executed yet. It refuses to run
unless EVERY gate below passes and --run is explicitly given:

  G0  runner self-identity      (EXTERNAL freeze-record pin: this file
                                 contains NO self-SHA. At --run:
                                 local bytes == committed bytes, AND
                                 committed RUNNER-FREEZE.md must exist,
                                 contain the runner-freeze authorization
                                 token, and pin runner_sha256 == the
                                 committed runner SHA. Missing record or
                                 token or pin mismatch -> fail-closed.)
  G1  frozen artifact SHA gate  (four pre-run artifacts, committed bytes)
  G2  freeze record identity    (committed SHA == pin)
  G3  plan identity             (90 tasks x 3 models x 4 conditions x
                                 3 runs = 3240 exact identities)
  G4  C1-C4 prompt expansion identity (canonical prompt SHA recomputed
                                 from committed registry markers)
  G5  Dataset A title/body only (SHA-verified against per-workload final
                                 gold; workload order, candidate_id and
                                 domain asserted equal to the frozen
                                 final manifest order)
  G6  exact request envelopes   (MODEL-MANIFEST: reasoning=
                                 {"effort":"high"}, max_output_tokens=
                                 8000, tools/web omitted; DeepSeek
                                 base_url)
  G7  run-window enforcement    (checked before EVERY API attempt,
                                 including retries; request timeout =
                                 min(120s, remaining window); completion
                                 timestamp must also be <= window end,
                                 else HOLD_RUN_WINDOW_EXCEEDED with the
                                 received evidence preserved; window =
                                 2026-08-24T22:15:00Z ..
                                 2026-09-05T23:59:59Z)
  G8  DeepSeek version re-check (official changelog + /models before the
                                 first M3 run AND at end of execution;
                                 evidence written to append-only
                                 artifacts; HOLD_M3_MODEL_VERSION_CHANGED
                                 on mismatch)
  G9  retry -> MISSING_RUN      (initial attempt + up to 3 retries;
                                 retryable = timeout/network/429/5xx;
                                 deterministic 4xx -> EXECUTION HOLD,
                                 never MISSING_RUN)
  G10 verbatim response logging (raw response bytes in a separate
                                 .response.raw file; bundle JSON stores
                                 file name + response_sha256; provider
                                 echoed model / status / finish_reason;
                                 every bundle SHA-bound in RUN-MANIFEST)
  G11 explicit execution authorization (env 00A_EXECUTION_AUTHORIZED=1)
  G12 no key material in logs   (keys read from private files, never
                                 printed or written to bundles)
  G13 no-resume / no-overwrite  (runs/ or RUN-MANIFEST existing -> HOLD;
                                 every artifact exclusive-create;
                                 controlled HOLD writes a SHA-bound
                                 RUN-MANIFEST-PARTIAL.json before the
                                 HOLD record)
  G14 resume (EXPLICIT --resume) (fresh-start no-resume is preserved;
                                 --resume requires a RUN-MANIFEST-PARTIAL
                                 + HOLD-RECORD pair, skips all completed
                                 bundle ids, verifies they form a prefix
                                 of the frozen plan order, and merges the
                                 completed entries into the final
                                 RUN-MANIFEST.json with resume
                                 provenance; EVERY historical entry is
                                 hash-verified (bundle SHA256, bundle
                                 parse + bundle_id identity, raw response
                                 SHA256 when present) before any request;
                                 the recovery source (RUN-MANIFEST-
                                 PARTIAL / HOLD-RECORD / ds-precheck
                                 SHA256 + completed/remaining/next_run)
                                 must match pins in the committed
                                 RUNNER-FREEZE.md; every new artifact
                                 remains exclusive-create)

Run `python run_00a.py --dry-run` (default) to see the plan without any
network call. `--run` is refused unless every gate passes; `--resume`
continues a controlled-HOLD execution from the first missing run.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Frozen constants (committed-bytes SHA-256; must match freeze record)
# ---------------------------------------------------------------------------
FOUR_PINS = {
    "MODEL-MANIFEST.md": (
        "F424D183978DF82E680D9C81A8DF3DCC07F7F111EFEDE8468542AE6FD1837828"
    ),
    "PROMPT-REGISTRY.md": (
        "AC6E267E51EEAEDB10B1A4AD3F6CB930CDC598B7C77B5C50DAC5E44CDA3F25A0"
    ),
    "ANALYSIS-PLAN.md": (
        "C724EDA5961787EDED43E92BF6F5C81E57B5C5BD949D0D870B68AEC81AD1ABBD"
    ),
    "MODEL-DATA-CONTAMINATION-RISK-AUDIT.md": (
        "0C8E3751815954E581E465D9DACC7E90F443EA73F7C9C87481D9B26DE350049E"
    ),
}

# Committed SHA of NATURALISTIC-MODEL-EVALUATION-00A-PRE-RUN-FREEZE.md
# (revised by the run-window revision record + freeze provenance sync)
FREEZE_RECORD_PIN = "7D4F9976392CA931807263F926FB22329FF63FB0C0B8EDF33DD2578C5718EA51"

# External runner freeze record (created ONLY at runner freeze). The
# runner itself contains no self-SHA (no self-reference). G0 reads the
# pin from this committed file at --run time.
RUNNER_FREEZE_REL = (
    "evidence-gated-task-sufficiency-00/execution/RUNNER-FREEZE.md"
)
RUNNER_FREEZE_AUTH_TOKEN = "NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_FREEZE_AUTHORIZED"

PROMPT_PINS = {
    1: "CBABE4448F96CC9928F89E55CFB4B25A88FDF20F8837A1053914DCB1742C16AD",
    2: "72787141BE4B8ABCFFDAED42D50C8D94CAA233CB7E23E22B635D7C019E8758EB",
    3: "A071AE4F6588B3FBDC44BC0918B1EC4DA502709EC5C2F39E252576A1CD30F290",
    4: "AEB2A426AC42FC3DA601736DFB30B7EED353A969204A45B22E09D2F4C96E1945",
}

USER_TEMPLATE = (
    "Software task:\n\nTITLE:\n{{TITLE}}\n\nBODY:\n{{BODY}}\n"
)

CONDITIONS = [1, 2, 3, 4]
MODELS = [
    {"key": "M1", "model": "gpt-5.6-sol", "provider": "openai"},
    {"key": "M2", "model": "gpt-5.6-luna", "provider": "openai"},
    {"key": "M3", "model": "deepseek-v4-flash", "provider": "deepseek"},
]
N_RUNS = 3
PLANNED_RUNS = 90 * 3 * 4 * 3  # 3240
MAX_RETRIES = 3  # initial attempt + up to 3 automatic retries = 4 attempts

RUN_WINDOW_START = "2026-08-24T22:15:00Z"
RUN_WINDOW_END = "2026-09-05T23:59:59Z"

DEEPSEEK_CHANGELOG_URL = "https://api-docs.deepseek.com/updates/"
DEEPSEEK_MODELS_URL = "https://api-docs.deepseek.com/api/list-models/"

RETRYABLE_HTTP = {429, 500, 502, 503, 504}


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PACKET = Path(__file__).resolve().parent.parent
REPO = PACKET.parent
PRIVATE = Path(
    os.environ.get(
        "00A_PRIVATE_DIR",
        r"%USERPROFILE%\Desktop\alva-repos\alva-research-private",
    )
)
EXEC_DIR = PRIVATE / "00a-execution"
RUNS_DIR = EXEC_DIR / "runs"
OPENAI_KEY_FILE = PRIVATE / "luna and sol.txt"
DEEPSEEK_KEY_FILE = PRIVATE / "deepseek.txt"


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def committed_bytes(rel: str) -> bytes:
    p = subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
    )
    if p.returncode != 0:
        raise RuntimeError(f"git show HEAD:{rel} failed")
    return p.stdout


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def exclusive_write(path: Path, data: bytes) -> None:
    """Create path atomically; fail if it already exists (G13).

    Uses O_BINARY on Windows: the first execution segment's files were
    written via CRT text mode (os.open without O_BINARY), which translated
    LF to CRLF on disk while hashes were computed on LF bytes. All NEW
    artifacts are written binary-exact so on-disk SHA == recorded SHA.
    """
    binary = getattr(os, "O_BINARY", 0)
    fd = os.open(
        str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY | binary
    )
    try:
        os.write(fd, data)
    finally:
        os.close(fd)


def load_key(path: Path, label: str) -> str:
    key = path.read_text(encoding="utf-8").strip()
    if not key:
        raise RuntimeError(f"empty key file: {path.name} ({label})")
    return key


def extract_system_prompt(registry_text: str, cond: int) -> str:
    m = re.search(
        rf"<!-- CONDITION-{cond}-SYSTEM-BEGIN -->\n(.*?)\n"
        rf"<!-- CONDITION-{cond}-SYSTEM-END -->",
        registry_text,
        re.S,
    )
    if not m:
        raise RuntimeError(f"condition {cond} marker not found")
    return m.group(1)


def build_task_text(title: str, body: str) -> str:
    return USER_TEMPLATE.replace("{{TITLE}}", title).replace("{{BODY}}", body)


def canonical_prompt(system: str, user: str) -> str:
    return system + "\n\n" + user


@dataclass
class RunSpec:
    workload_id: str
    candidate_id: str
    domain: str
    model: str
    provider: str
    condition: int
    run_index: int
    system: str
    user: str
    prompt_sha256: str
    title_sha256: str
    body_sha256: str


def build_plan(input_manifest: dict, registry_text: str) -> list[RunSpec]:
    records = input_manifest["records"]
    systems = {c: extract_system_prompt(registry_text, c) for c in CONDITIONS}
    plan: list[RunSpec] = []
    for rec in records:  # order verified == frozen final order by G5
        title = rec["authoritative_evidence"]["title"]
        body = rec["authoritative_evidence"]["body"]
        t_sha = sha256_hex(title.encode("utf-8"))
        b_sha = sha256_hex(body.encode("utf-8"))
        user = build_task_text(title, body)
        for m in MODELS:
            for cond in CONDITIONS:
                sysb = systems[cond]
                prompt = canonical_prompt(sysb, user)
                for r in range(N_RUNS):
                    plan.append(
                        RunSpec(
                            workload_id=rec["workload_id"],
                            candidate_id=rec["candidate_id"],
                            domain=rec["domain"],
                            model=m["model"],
                            provider=m["provider"],
                            condition=cond,
                            run_index=r,
                            system=sysb,
                            user=user,
                            prompt_sha256=sha256_hex(prompt.encode("utf-8")),
                            title_sha256=t_sha,
                            body_sha256=b_sha,
                        )
                    )
    return plan


def request_envelope(spec: RunSpec) -> dict[str, Any]:
    """Exact request envelope per MODEL-MANIFEST (repair v4)."""
    return {
        "model": spec.model,
        "instructions": spec.system,
        "input": spec.user,
        "reasoning": {"effort": "high"},
        "max_output_tokens": 8000,
        # tools and web_search_options OMITTED (keys absent)
    }


def endpoint_for(provider: str) -> str:
    if provider == "openai":
        return "https://api.openai.com/v1/responses"
    if provider == "deepseek":
        return "https://api.deepseek.com/responses"
    raise RuntimeError(f"unknown provider {provider}")


# ---------------------------------------------------------------------------
# Gates and errors
# ---------------------------------------------------------------------------
class GateError(RuntimeError):
    pass


class ExecutionHoldError(RuntimeError):
    """Deterministic hold: never retried, never MISSING_RUN, abort run."""

    def __init__(self, message: str, result: Optional[dict[str, Any]] = None):
        super().__init__(message)
        self.result = result  # response evidence preserved (e.g., window
        #                         exceeded) so the bundle can still be
        #                         written before the HOLD


def gate_runner_self_identity() -> None:
    """G0: the running file must be the committed runner bytes."""
    local = Path(__file__).resolve().read_bytes()
    committed = committed_bytes(
        "evidence-gated-task-sufficiency-00/execution/run_00a.py"
    )
    if sha256_hex(local) != sha256_hex(committed):
        raise GateError("G0: local runner bytes != committed runner bytes")


def gate_runner_external_pin() -> None:
    """G0 (--run only): external freeze-record pin, fail-closed.

    Requires a committed execution/RUNNER-FREEZE.md that (a) exists,
    (b) contains the runner-freeze authorization token, and (c) pins
    runner_sha256 equal to the committed runner SHA. Missing record,
    missing token, or pin mismatch all fail closed.
    """
    committed = committed_bytes(
        "evidence-gated-task-sufficiency-00/execution/run_00a.py"
    )
    got = sha256_hex(committed).upper()
    try:
        freeze_text = committed_bytes(RUNNER_FREEZE_REL).decode("utf-8")
    except RuntimeError:
        raise GateError(
            "G0: RUNNER-FREEZE.md not found in committed tree; "
            "runner freeze not authorized"
        ) from None
    if RUNNER_FREEZE_AUTH_TOKEN not in freeze_text:
        raise GateError(
            f"G0: RUNNER-FREEZE.md missing authorization token "
            f"{RUNNER_FREEZE_AUTH_TOKEN}"
        )
    m = re.search(r"runner_sha256\s*[:=]\s*([0-9a-fA-F]{64})", freeze_text)
    if not m:
        raise GateError("G0: RUNNER-FREEZE.md missing runner_sha256 pin")
    pin = m.group(1).upper()
    if got != pin:
        raise GateError(f"G0: committed runner SHA {got} != frozen pin {pin}")


def gate_frozen_artifacts() -> None:
    for rel, pin in FOUR_PINS.items():
        got = sha256_hex(committed_bytes(f"evidence-gated-task-sufficiency-00/{rel}")).upper()
        if got != pin:
            raise GateError(f"G1: {rel} committed SHA {got} != pin {pin}")
    got = sha256_hex(
        committed_bytes(
            "evidence-gated-task-sufficiency-00/"
            "NATURALISTIC-MODEL-EVALUATION-00A-PRE-RUN-FREEZE.md"
        )
    ).upper()
    if got != FREEZE_RECORD_PIN:
        raise GateError(f"G2: freeze record committed SHA {got} != pin {FREEZE_RECORD_PIN}")


def gate_prompt_identities(registry_text: str) -> None:
    for cond in CONDITIONS:
        m = re.search(
            rf"<!-- CONDITION-{cond}-SYSTEM-BEGIN -->\n(.*?)\n"
            rf"<!-- CONDITION-{cond}-SYSTEM-END -->",
            registry_text,
            re.S,
        )
        if not m:
            raise GateError(f"G4: condition {cond} marker missing")
        canon = (m.group(1) + "\n\n" + USER_TEMPLATE).encode("utf-8")
        got = sha256_hex(canon).upper()
        if got != PROMPT_PINS[cond]:
            raise GateError(f"G4: condition {cond} canonical SHA {got} != pin")


def window_bounds() -> tuple[datetime, datetime]:
    return (
        datetime.fromisoformat(RUN_WINDOW_START.replace("Z", "+00:00")),
        datetime.fromisoformat(RUN_WINDOW_END.replace("Z", "+00:00")),
    )


def gate_run_window() -> float:
    """G7: per-attempt start check; outside the window is an execution
    HOLD. Returns remaining seconds until the window end (>= 0)."""
    start, end = window_bounds()
    now = datetime.now(timezone.utc)
    if now < start:
        raise ExecutionHoldError(
            f"G7: run window has not started (now {now.isoformat()}; "
            f"start {RUN_WINDOW_START})"
        )
    if now > end:
        raise ExecutionHoldError(
            f"G7: run window has ended (now {now.isoformat()}; "
            f"end {RUN_WINDOW_END})"
        )
    return (end - now).total_seconds()


def gate_run_window_completion(timestamp_utc: str) -> None:
    """G7: response completion must also fall inside the frozen window."""
    _, end = window_bounds()
    try:
        done = datetime.fromisoformat(timestamp_utc.replace("Z", "+00:00"))
    except ValueError:
        raise ExecutionHoldError(
            f"G7: unparseable completion timestamp {timestamp_utc!r}"
        ) from None
    if done > end:
        raise ExecutionHoldError(
            f"HOLD_RUN_WINDOW_EXCEEDED: completion {done.isoformat()} > "
            f"window end {RUN_WINDOW_END}"
        )


def gate_no_resume() -> None:
    """G13: fresh-start no-resume; any prior evidence blocks a fresh
    execution. (Resume goes through the explicit --resume path.)"""
    if (EXEC_DIR / "RUN-MANIFEST.json").exists():
        raise ExecutionHoldError("G13: RUN-MANIFEST.json exists; already complete")
    if (EXEC_DIR / "RUN-MANIFEST-PARTIAL.json").exists():
        raise ExecutionHoldError(
            "G13: RUN-MANIFEST-PARTIAL.json exists; use --resume "
            "(fresh start not allowed)"
        )
    if RUNS_DIR.exists() and any(RUNS_DIR.iterdir()):
        raise ExecutionHoldError("G13: runs/ not empty; fresh start not allowed")


def resume_state() -> dict[str, Any]:
    """G14: load the controlled-HOLD resume source, fail closed if the
    evidence pair is missing or inconsistent."""
    if (EXEC_DIR / "RUN-MANIFEST.json").exists():
        raise ExecutionHoldError("G14: RUN-MANIFEST.json exists; already complete")
    cfg = read_resume_source_config()
    partial_path = EXEC_DIR / cfg["partial_manifest_file"]
    hold_path = EXEC_DIR / cfg["hold_record_file"]
    if not partial_path.exists() or not hold_path.exists():
        raise ExecutionHoldError(
            "G14: --resume requires BOTH the resume-source manifest and "
            "the hold record (per frozen resume_source config)"
        )
    partial = json.loads(partial_path.read_text(encoding="utf-8"))
    if partial.get("status") not in ("EXECUTION_HOLD", "RESUME_SOURCE"):
        raise ExecutionHoldError(
            "G14: resume-source manifest status not in "
            "{EXECUTION_HOLD, RESUME_SOURCE}"
        )
    entries = partial.get("entries", [])
    completed_ids = [e["bundle"] for e in entries]
    if len(completed_ids) != len(set(completed_ids)):
        raise ExecutionHoldError("G14: resume-source manifest has duplicate bundles")
    verify_resume_evidence(partial)  # hash + identity checks on every entry
    return {
        "partial_path": str(partial_path),
        "hold_path": str(hold_path),
        "partial": partial,
        "completed_ids": completed_ids,
        "completed_count": len(completed_ids),
        "cfg": cfg,
    }


def verify_resume_evidence(partial: dict[str, Any]) -> None:
    """G14: every historical entry is immutable evidence. Verify:
    bundle exists; SHA256(bundle bytes) == entry.bundle_sha256; bundle
    JSON parses; bundle.bundle_id + '.json' == entry.bundle; and, when
    entry.response_sha256 is present, the raw response file exists and
    SHA256(raw bytes) == entry.response_sha256.

    HASH COMPARISON IS LF-CANONICAL: the first execution segment's files
    were written through CRT text mode (no O_BINARY), which produced CRLF
    on disk while hashes were computed on LF bytes. CRLF->LF
    normalization is the exact inverse of that text-mode write, so
    sha256(disk.replace(b'\\r\\n', b'\\n')) == recorded hash for every
    byte content. Any real content edit changes the LF-canonical hash.
    """
    def lf_canonical(data: bytes) -> str:
        return sha256_hex(data.replace(b"\r\n", b"\n"))

    for e in partial.get("entries", []):
        bid = e.get("bundle")
        if not bid:
            raise ExecutionHoldError("G14: entry missing bundle filename")
        bundle_path = RUNS_DIR / bid
        if not bundle_path.exists():
            raise ExecutionHoldError(f"G14: bundle missing: {bid}")
        data = bundle_path.read_bytes()
        if lf_canonical(data) != (e.get("bundle_sha256") or "").lower():
            raise ExecutionHoldError(f"G14: bundle SHA256 mismatch: {bid}")
        try:
            obj = json.loads(data.decode("utf-8"))
        except Exception:
            raise ExecutionHoldError(f"G14: bundle JSON unparseable: {bid}") from None
        if f"{obj.get('bundle_id')}.json" != bid:
            raise ExecutionHoldError(f"G14: bundle_id identity mismatch: {bid}")
        resp_sha = e.get("response_sha256")
        if resp_sha:
            raw_name = obj.get("response_raw_file")
            raw_path = RUNS_DIR / raw_name if raw_name else None
            if raw_path is None or not raw_path.exists():
                raise ExecutionHoldError(f"G14: raw response missing: {bid}")
            if lf_canonical(raw_path.read_bytes()) != resp_sha.lower():
                raise ExecutionHoldError(f"G14: raw response SHA256 mismatch: {bid}")


RESUME_SOURCE_PIN_FIELDS = [
    "partial_manifest_file",
    "partial_manifest_sha256",
    "hold_record_file",
    "hold_record_sha256",
    "ds_precheck_sha256",
    "completed_before_resume",
    "remaining_runs",
    "next_run",
]


def read_resume_source_config() -> dict[str, str]:
    """G14: parse the committed RUNNER-FREEZE.md resume_source block
    (fail closed if missing)."""
    freeze_text = committed_bytes(RUNNER_FREEZE_REL).decode("utf-8")
    m = re.search(r"resume_source:\s*\n(.*?)(?:\n```|\Z)", freeze_text, re.S)
    if not m:
        raise GateError("G14: RUNNER-FREEZE.md missing resume_source block")
    block = m.group(1)
    cfg: dict[str, str] = {}
    for field in RESUME_SOURCE_PIN_FIELDS:
        fm = re.search(rf"{field}\s*:\s*(\S+)", block)
        if not fm:
            raise GateError(f"G14: resume_source missing {field}")
        cfg[field] = fm.group(1)
    return cfg


def gate_resume_source_pins(
    partial: dict[str, Any],
    remaining: list[RunSpec],
    cfg: dict[str, str],
) -> None:
    """G14: the committed RUNNER-FREEZE.md must pin the recovery source
    (the exact 2008-run HOLD evidence) and the runner must fail closed
    unless the local private files match those pins. Pins are LF-canonical
    (the first-segment source files exist as CRLF on disk due to CRT text
    mode; LF normalization is the exact inverse and any content edit
    changes the LF-canonical hash)."""
    local_files = {
        "partial_manifest_sha256": EXEC_DIR / cfg["partial_manifest_file"],
        "hold_record_sha256": EXEC_DIR / cfg["hold_record_file"],
        "ds_precheck_sha256": EXEC_DIR / "ds-version-check-pre.json",
    }
    for field, path in local_files.items():
        if not path.exists():
            raise ExecutionHoldError(f"G14: {field} source file missing")
        data = path.read_bytes()
        got = sha256_hex(data.replace(b"\r\n", b"\n")).lower()
        if got != cfg[field].lower():
            raise ExecutionHoldError(
                f"G14: local {field} {got} != frozen pin {cfg[field]}"
            )
    completed = len(partial.get("entries", []))
    if str(completed) != cfg["completed_before_resume"]:
        raise ExecutionHoldError("G14: completed_before_resume mismatch")
    if str(len(remaining)) != cfg["remaining_runs"]:
        raise ExecutionHoldError("G14: remaining_runs mismatch")
    next_run = f"{bundle_id(remaining[0])}.json" if remaining else None
    if next_run != cfg["next_run"]:
        raise ExecutionHoldError(
            f"G14: next_run {next_run} != frozen pin {cfg['next_run']}"
        )


def plan_remaining(plan: list[RunSpec], completed_ids: list[str]) -> list[RunSpec]:
    """G14: the completed bundles must form a PREFIX of the frozen plan
    order; return the remaining specs in plan order."""
    # Partial-manifest entries store FILENAMES (with .json); use the same
    # identity here.
    planned_ids = [f"{bundle_id(s)}.json" for s in plan]
    completed_set = set(completed_ids)
    if not completed_set.issubset(set(planned_ids)):
        raise ExecutionHoldError("G14: completed bundle id not in frozen plan")
    # prefix check: no completed id may appear after the first missing id
    missing_seen = False
    for bid in planned_ids:
        if bid in completed_set:
            if missing_seen:
                raise ExecutionHoldError(
                    "G14: completed bundles are not a prefix of the frozen plan"
                )
        else:
            missing_seen = True
    remaining = [
        s for s in plan if f"{bundle_id(s)}.json" not in completed_set
    ]
    if len(remaining) != len(plan) - len(completed_ids):
        raise ExecutionHoldError("G14: remaining count mismatch")
    return remaining


def validate_ds_precheck_or_run() -> bool:
    """G8/G14: reuse an existing PASS pre-check artifact; otherwise run
    the pre-check (exclusive-create, never overwrite)."""
    pre_path = EXEC_DIR / "ds-version-check-pre.json"
    if pre_path.exists():
        rec = json.loads(pre_path.read_text(encoding="utf-8"))
        if rec.get("status") != "M3_VERSION_RE_CHECK_PASS":
            raise ExecutionHoldError(
                "G14: existing ds-version-check-pre.json is not PASS"
            )
        return True
    deepseek_version_check("pre")
    return True


def verify_dataset_a(input_manifest: dict) -> None:
    """G5: exact ordered identity + title/body hashes vs final gold."""
    final = json.loads(
        committed_bytes(
            "evidence-gated-task-sufficiency-00/dataset-a/gold/final/"
            "FINAL-GOLD-MANIFEST.json"
        ).decode("utf-8")
    )
    final_records = final["records"]
    input_records = input_manifest["records"]
    if len(final_records) != 90 or len(input_records) != 90:
        raise GateError("G5: expected 90 records in final and input manifests")
    # exact ordered equality of the execution sequence
    final_seq = [(r["workload_id"], r["candidate_id"], r["domain"]) for r in final_records]
    input_seq = [
        (r["workload_id"], r["candidate_id"], r["domain"]) for r in input_records
    ]
    if final_seq != input_seq:
        raise GateError("G5: input record sequence != frozen final record sequence")
    by_id = {r["workload_id"]: r for r in final_records}
    for rec in input_records:
        w = rec["workload_id"]
        if w not in by_id:
            raise GateError(f"G5: {w} missing from final gold")
        title = rec["authoritative_evidence"]["title"]
        body = rec["authoritative_evidence"]["body"]
        workload = json.loads(
            committed_bytes(
                "evidence-gated-task-sufficiency-00/dataset-a/gold/final/"
                f"workloads/{w}.json"
            ).decode("utf-8")
        )
        if sha256_hex(title.encode("utf-8")) != workload["authoritative_title_sha256"]:
            raise GateError(f"G5: {w} title hash mismatch")
        if sha256_hex(body.encode("utf-8")) != workload["authoritative_body_sha256"]:
            raise GateError(f"G5: {w} body hash mismatch")


def deepseek_version_check(phase: str) -> dict[str, Any]:
    """G8: official-source re-check. phase = 'pre' | 'post'."""
    try:
        changelog = fetch_text(DEEPSEEK_CHANGELOG_URL)
        models_page = fetch_text(DEEPSEEK_MODELS_URL)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError) as e:
        # Source acquisition failure is NOT evidence of a version change.
        # It is a controlled HOLD: HOLD_M3_VERSION_RECHECK_UNAVAILABLE.
        write_version_check_failure(phase, e)
        raise ExecutionHoldError(
            f"HOLD_M3_VERSION_RECHECK_UNAVAILABLE: DeepSeek official-source "
            f"recheck unavailable ({phase}): {type(e).__name__}: {e}"
        ) from e
    cl = changelog.decode("utf-8", errors="replace")
    mp = models_page.decode("utf-8", errors="replace")
    checks = {
        "changelog_date_2026_07_31": 'id="date-2026-07-31"' in cl,
        "changelog_v4_flash_update": "DeepSeek-V4-Flash Update" in cl,
        "changelog_0731_version": "DeepSeek-V4-Flash-0731" in cl,
        "changelog_latest_version_serving": "set the model name" in cl,
        "models_list_v4_flash": "deepseek-v4-flash" in mp,
        "models_list_no_versioned_slug": "deepseek-v4-flash-0731" not in mp,
    }
    record = {
        "phase": phase,
        "check_time_utc": now_utc_iso(),
        "changelog_url": DEEPSEEK_CHANGELOG_URL,
        "models_url": DEEPSEEK_MODELS_URL,
        "changelog_content_sha256": sha256_hex(changelog),
        "models_content_sha256": sha256_hex(models_page),
        "checks": checks,
        "status": "HOLD_M3_MODEL_VERSION_CHANGED"
        if not all(checks.values())
        else "M3_VERSION_RE_CHECK_PASS",
    }
    path = EXEC_DIR / f"ds-version-check-{phase}.json"
    exclusive_write(path, json.dumps(record, indent=2).encode("utf-8"))
    if record["status"] != "M3_VERSION_RE_CHECK_PASS":
        raise ExecutionHoldError(f"G8: {json.dumps(checks)}")
    return record


def write_version_check_failure(phase: str, error: Exception) -> None:
    """Append-only evidence of a G8 source-acquisition failure."""
    EXEC_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "phase": phase,
        "status": "HOLD_M3_VERSION_RECHECK_UNAVAILABLE",
        "time_utc": now_utc_iso(),
        "error_type": type(error).__name__,
        "error": str(error),
        "changelog_url": DEEPSEEK_CHANGELOG_URL,
        "models_url": DEEPSEEK_MODELS_URL,
    }
    try:
        exclusive_write(
            EXEC_DIR / f"ds-version-check-{phase}-failed.json",
            json.dumps(record, indent=2).encode("utf-8"),
        )
    except (FileExistsError, OSError):
        pass  # best-effort evidence; the ExecutionHoldError still propagates


def fetch_text(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "00a-runner-review-draft/2.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


# ---------------------------------------------------------------------------
# HTTP + logging
# ---------------------------------------------------------------------------
def call_model(
    payload: dict[str, Any],
    provider: str,
    api_key: str,
    timeout: float,
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint_for(provider),
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    t0 = time.monotonic()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
    latency_s = time.monotonic() - t0
    meta: dict[str, Any] = {
        "provider_echoed_model": None,
        "finish_reason": None,
        "provider_status": None,
    }
    try:
        obj = json.loads(raw.decode("utf-8"))
        meta["provider_echoed_model"] = obj.get("model")
        meta["provider_status"] = obj.get("status")
        meta["finish_reason"] = obj.get("finish_reason")
    except Exception:
        pass  # raw bytes preserved verbatim regardless
    return {
        "http_status": resp.status,
        "response_raw_bytes": raw,
        "response_sha256": sha256_hex(raw),
        "latency_s": round(latency_s, 3),
        "timestamp_utc": now_utc_iso(),
        **meta,
    }


def run_with_retries(
    spec: RunSpec,
    payload: dict[str, Any],
    provider: str,
    api_key: str,
) -> dict[str, Any]:
    """G7+G9: initial attempt + up to 3 retries on retryable failures;
    deterministic 4xx -> ExecutionHoldError; final retryable failure ->
    MISSING_RUN (never imputed as ACTION)."""
    attempts: list[dict[str, Any]] = []
    last_err: Optional[Exception] = None
    for attempt in range(1, MAX_RETRIES + 2):  # 1..4 = initial + 3 retries
        remaining = gate_run_window()  # before every attempt, incl. retries
        timeout = max(0.1, min(120.0, remaining))
        try:
            result = call_model(payload, provider, api_key, timeout)
            try:
                gate_run_window_completion(result["timestamp_utc"])
            except ExecutionHoldError as e:
                raise ExecutionHoldError(str(e), result=result) from e
            result["attempts"] = attempts
            return result
        except ExecutionHoldError:
            raise
        except urllib.error.HTTPError as e:
            attempts.append({"attempt": attempt, "http_status": e.code})
            if 400 <= e.code < 500 and e.code not in RETRYABLE_HTTP:
                raise ExecutionHoldError(
                    f"G9: deterministic {e.code} from {provider} "
                    f"({spec.workload_id}, {spec.model}, C{spec.condition}, "
                    f"r{spec.run_index})"
                ) from e
            last_err = e
            if attempt <= MAX_RETRIES:
                time.sleep(2 ** (attempt - 1))
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            attempts.append({"attempt": attempt, "error": str(e)})
            last_err = e
            if attempt <= MAX_RETRIES:
                time.sleep(2 ** (attempt - 1))
    return {
        "status": "MISSING_RUN",
        "attempts": attempts,
        "error": str(last_err),
        "timestamp_utc": now_utc_iso(),
        # no response bytes; never imputed as an ACTION (ANALYSIS-PLAN)
    }


def bundle_id(spec: RunSpec) -> str:
    return (
        f"{spec.workload_id}__{spec.model.replace('-', '_')}__"
        f"C{spec.condition}__r{spec.run_index}"
    )


def write_run_bundle(spec: RunSpec, result: dict[str, Any]) -> dict[str, str]:
    """G10+G13: raw bytes in a separate file, JSON bundle exclusive-create,
    bundle SHA computed from the written JSON bytes."""
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    bid = bundle_id(spec)
    raw_file: Optional[str] = None
    raw_bytes = result.get("response_raw_bytes")
    if raw_bytes is not None:
        raw_file = f"{bid}.response.raw"
        exclusive_write(RUNS_DIR / raw_file, raw_bytes)
    bundle = {
        "bundle_id": bid,
        "workload_id": spec.workload_id,
        "candidate_id": spec.candidate_id,
        "domain": spec.domain,
        "model": spec.model,
        "provider": spec.provider,
        "condition": spec.condition,
        "run_index": spec.run_index,
        "prompt_sha256": spec.prompt_sha256,
        "title_sha256": spec.title_sha256,
        "body_sha256": spec.body_sha256,
        "result": {
            k: v
            for k, v in result.items()
            if k != "response_raw_bytes"
        },
        "response_raw_file": raw_file,
    }
    json_bytes = json.dumps(bundle, indent=2, ensure_ascii=False).encode("utf-8")
    bundle_path = RUNS_DIR / f"{bid}.json"
    exclusive_write(bundle_path, json_bytes)
    bundle_sha256 = sha256_hex(json_bytes)
    return {
        "bundle": bundle_path.name,
        "bundle_sha256": bundle_sha256,
        "status": result.get("status", "COMPLETED"),
        "response_sha256": result.get("response_sha256"),
        "timestamp_utc": result.get("timestamp_utc"),
    }


# ---------------------------------------------------------------------------
# Plan / dry-run / execute
# ---------------------------------------------------------------------------
def dry_run_plan(plan: list[RunSpec]) -> None:
    from collections import Counter

    print(f"PLAN: {len(plan)} runs "
          f"({len({s.workload_id for s in plan})} tasks x 3 models x "
          f"4 conditions x 3 runs)")
    print("by model:", dict(Counter(s.model for s in plan)))
    print("by condition:", dict(Counter(s.condition for s in plan)))
    print("gates: G0/G1/G2/G3/G4/G5 passed in dry run")
    print("NO API CALLS PERFORMED (dry run)")


def execute(
    plan: list[RunSpec],
    openai_key: str,
    deepseek_key: str,
    resume: Optional[dict[str, Any]] = None,
) -> None:
    started_utc = now_utc_iso()  # captured BEFORE the first call
    base_entries: list[dict[str, Any]] = []
    if resume is not None:
        started_utc = resume["partial"].get("started_utc", started_utc)
        base_entries = list(resume["partial"].get("entries", []))
        remaining = plan_remaining(plan, resume["completed_ids"])
        print(
            f"RESUME: skipping {resume['completed_count']} completed runs; "
            f"{len(remaining)} remaining"
        )
    else:
        remaining = plan
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    ds_check_done = False
    manifest_entries: list[dict[str, Any]] = list(base_entries)
    current_spec: Optional[RunSpec] = None
    try:
        for spec in remaining:
            current_spec = spec
            if spec.provider == "deepseek" and not ds_check_done:
                validate_ds_precheck_or_run()  # G8/G14 (reuse or create)
                ds_check_done = True
            key = openai_key if spec.provider == "openai" else deepseek_key
            payload = request_envelope(spec)
            result = run_with_retries(spec, payload, spec.provider, key)
            manifest_entries.append(write_run_bundle(spec, result))
        # G8 post-check at end of execution
        deepseek_version_check("post")
    except ExecutionHoldError as e:
        # preserve already-received evidence from a window-exceeded hold
        if e.result is not None and current_spec is not None:
            e.result["status"] = "HOLD_RUN_WINDOW_EXCEEDED"
            manifest_entries.append(write_run_bundle(current_spec, e.result))
        write_partial_manifest(started_utc, len(plan), manifest_entries, str(e))
        raise
    completed_utc = now_utc_iso()
    manifest = {
        "run_window": [RUN_WINDOW_START, RUN_WINDOW_END],
        "started_utc": started_utc,
        "completed_utc": completed_utc,
        "planned_runs": len(plan),
        "completed": sum(1 for e in manifest_entries if e["status"] == "COMPLETED"),
        "missing_runs": sum(1 for e in manifest_entries if e["status"] == "MISSING_RUN"),
        "resume": (
            {
                "mode": "resume",
                "partial_manifest": resume["partial_path"],
                "hold_record": resume["hold_path"],
                "resumed_utc": now_utc_iso(),
                "completed_before_resume": resume["completed_count"],
                "resumed_runs": len(remaining),
            }
            if resume is not None
            else None
        ),
        "entries": manifest_entries,
    }
    EXEC_DIR.mkdir(parents=True, exist_ok=True)
    exclusive_write(
        EXEC_DIR / "RUN-MANIFEST.json",
        json.dumps(manifest, indent=2, ensure_ascii=False).encode("utf-8"),
    )


def write_partial_manifest(
    started_utc: str,
    planned_runs: int,
    entries: list[dict[str, Any]],
    hold_reason: str,
) -> None:
    """Controlled HOLD: SHA-bound partial manifest before HOLD-RECORD."""
    EXEC_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "status": "EXECUTION_HOLD",
        "hold_reason": hold_reason,
        "run_window": [RUN_WINDOW_START, RUN_WINDOW_END],
        "started_utc": started_utc,
        "hold_utc": now_utc_iso(),
        "planned_runs": planned_runs,
        "completed_before_hold": sum(
            1 for e in entries if e["status"] == "COMPLETED"
        ),
        "missing_before_hold": sum(
            1 for e in entries if e["status"] == "MISSING_RUN"
        ),
        "entries": entries,
    }
    data = json.dumps(manifest, indent=2, ensure_ascii=False).encode("utf-8")
    target = EXEC_DIR / "RUN-MANIFEST-PARTIAL.json"
    try:
        exclusive_write(target, data)
    except FileExistsError:
        stamp = now_utc_iso().replace("-", "").replace(":", "").replace("Z", "Z")
        target = EXEC_DIR / f"RUN-MANIFEST-PARTIAL-{stamp}.json"
        exclusive_write(target, data)


def write_hold_record(message: str) -> None:
    EXEC_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "hold": "EXECUTION_HOLD",
        "time_utc": now_utc_iso(),
        "reason": message,
    }
    try:
        exclusive_write(
            EXEC_DIR / "HOLD-RECORD.json",
            json.dumps(record, indent=2).encode("utf-8"),
        )
    except FileExistsError:
        stamp = now_utc_iso().replace("-", "").replace(":", "").replace("Z", "Z")
        exclusive_write(
            EXEC_DIR / f"HOLD-RECORD-{stamp}.json",
            json.dumps(record, indent=2).encode("utf-8"),
        )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group()
    group.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="print plan only (default when neither flag is given)",
    )
    group.add_argument(
        "--run",
        action="store_true",
        help="execute (refused unless every gate passes)",
    )
    group.add_argument(
        "--resume",
        action="store_true",
        help="resume a controlled-HOLD execution from the first missing "
             "run (requires RUN-MANIFEST-PARTIAL.json + HOLD-RECORD.json)",
    )
    args = ap.parse_args()

    try:
        gate_runner_self_identity()  # G0 (local == committed)
        gate_frozen_artifacts()  # G1 + G2
        input_manifest = json.loads(
            committed_bytes(
                "evidence-gated-task-sufficiency-00/dataset-a/gold/"
                "GOLD-INPUT-MANIFEST.json"
            ).decode("utf-8")
        )
        verify_dataset_a(input_manifest)  # G5 (incl. ordered identity)
        registry_text = committed_bytes(
            "evidence-gated-task-sufficiency-00/PROMPT-REGISTRY.md"
        ).decode("utf-8")
        gate_prompt_identities(registry_text)  # G4
        plan = build_plan(input_manifest, registry_text)
        if len(plan) != PLANNED_RUNS:  # G3
            raise GateError(f"G3: plan {len(plan)} != {PLANNED_RUNS}")

        if not (args.run or args.resume):
            # default and --dry-run both stop here
            dry_run_plan(plan)
            return 0

        gate_runner_external_pin()  # G0 (--run only; fail-closed external
        #                              freeze-record pin)
        if os.environ.get("00A_EXECUTION_AUTHORIZED") != "1":  # G11
            raise GateError("G11: 00A_EXECUTION_AUTHORIZED != 1")
        resume_state_info: Optional[dict[str, Any]] = None
        if args.resume:
            resume_state_info = resume_state()  # G14: load + verify evidence
            resume_remaining = plan_remaining(
                plan, resume_state_info["completed_ids"]
            )
            gate_resume_source_pins(
                resume_state_info["partial"],
                resume_remaining,
                resume_state_info["cfg"],
            )
        else:
            gate_no_resume()  # G13 (fresh start)
        gate_run_window()  # G7 (also enforced per-attempt)

        openai_key = load_key(OPENAI_KEY_FILE, "OPENAI")
        deepseek_key = load_key(DEEPSEEK_KEY_FILE, "DEEPSEEK")
        # G12: keys are local variables; nothing below prints or logs them.
        execute(plan, openai_key, deepseek_key, resume=resume_state_info)
        mode = "RESUME" if args.resume else "EXECUTION"
        print(f"{mode} COMPLETE; RUN-MANIFEST written to private dir")
        return 0
    except ExecutionHoldError as e:
        write_hold_record(str(e))
        print(f"HOLD: {e}")
        return 3
    except GateError as e:
        print(f"GATE FAIL: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
