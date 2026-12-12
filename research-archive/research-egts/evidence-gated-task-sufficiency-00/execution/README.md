# 00A RUNNER REVIEW PACKET (SANITIZED, DRAFT)

```text
status        : DRAFT FOR REVIEW — NOT FROZEN, NOT EXECUTED
authorization : NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_REVIEW_PACKET_DRAFT_AUTHORIZED
                + NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_EXECUTION_GATE_REPAIR_AUTHORIZED
date          : 2026-08-25
```

`run_00a.py` is the sanitized execution harness. It contains no API keys
and no private data. Keys and run outputs remain in
`alva-research-private/00a-execution/` (excluded from this repo by
`.gitignore`).

Review gates implemented in the runner:

```text
G0  runner self-identity: local file bytes == committed bytes; at --run,
    committed execution/RUNNER-FREEZE.md must exist, contain the runner-
    freeze authorization token, and pin runner_sha256 == committed runner
    SHA. The runner contains NO self-SHA (no self-reference); the pin is
    external, so freezing never modifies runner bytes. --run fails closed
    if the freeze record/token/pin is missing or mismatched.
G1  frozen artifact SHA gate (four pre-run artifacts, committed bytes)
G2  freeze record identity (committed SHA == pin)
G3  plan identity: 90 x 3 x 4 x 3 = 3240 exact run identities
G4  C1-C4 prompt expansion identity (canonical SHA from committed
    registry markers)
G5  Dataset A title/body only, SHA-verified vs per-workload final gold;
    workload sequence + candidate_id + domain asserted equal to the
    frozen final manifest order; no gold class/obligation content read
    into prompts
G6  exact request envelopes (reasoning={"effort":"high"},
    max_output_tokens=8000, tools/web omitted; DeepSeek base_url)
G7  run-window enforcement before EVERY API attempt incl. retries
    (UTC 2026-08-24T22:15:00Z .. 2026-09-05T23:59:59Z; START revised by
    NATURALISTIC_MODEL_EVALUATION_00A_RUN_WINDOW_PRE_EXECUTION_REVISION_AUTHORIZED,
    END unchanged; outside -> HOLD);
    request timeout = min(120s, remaining window); response completion
    timestamp must also be <= window end, else HOLD_RUN_WINDOW_EXCEEDED
    with the received raw evidence still written to the bundle
G8  DeepSeek version re-check (official changelog + /models before first
    M3 run AND at end of execution; append-only evidence artifacts;
    content mismatch -> HOLD_M3_MODEL_VERSION_CHANGED; source
    acquisition failure (timeout/DNS/HTTP/OS error) -> controlled HOLD
    HOLD_M3_VERSION_RECHECK_UNAVAILABLE with a failure evidence artifact;
    both paths produce RUN-MANIFEST-PARTIAL.json via the controlled-HOLD
    chain)
G9  retry -> MISSING_RUN: initial attempt + up to 3 retries;
    retryable = timeout/network/429/5xx; deterministic 4xx ->
    EXECUTION HOLD, never MISSING_RUN; MISSING_RUN never imputed as ACTION
G10 verbatim raw response bytes in separate .response.raw file; bundle
    JSON stores file name + response_sha256 + provider echoed model /
    status / finish_reason; every bundle_sha256 SHA-bound in RUN-MANIFEST;
    started_utc captured before first call, completed_utc after
G11 explicit execution authorization (00A_EXECUTION_AUTHORIZED=1)
G12 no key material in logs
G13 no-resume / no-overwrite: runs/ or RUN-MANIFEST existing -> HOLD;
    every artifact written with exclusive create; controlled HOLD writes
    a SHA-bound RUN-MANIFEST-PARTIAL.json (started_utc, hold_utc,
    planned/completed/missing, entries with bundle_sha256) before the
    HOLD-RECORD
G14 resume (explicit --resume): fresh-start no-resume is preserved;
    --resume requires RUN-MANIFEST-PARTIAL.json + HOLD-RECORD.json,
    (source manifest filename + hold record filename come from the
    committed RUNNER-FREEZE.md resume_source config; status may be
    EXECUTION_HOLD or RESUME_SOURCE), verifies completed bundles form a
    prefix of the frozen plan order and verifies EVERY historical entry
    (bundle SHA256, bundle parse + bundle_id identity, raw response
    SHA256 when present), skips completed runs, and merges them into the
    final RUN-MANIFEST.json with resume provenance (partial_manifest,
    hold_record, resumed_utc, completed_before_resume, resumed_runs); the
    recovery source (manifest / hold / ds-precheck LF-canonical SHA256 +
    completed/remaining/next_run) must match pins in the committed
    RUNNER-FREEZE.md; DeepSeek pre-check artifact is reused if already
    PASS; every new artifact remains exclusive-create (now with O_BINARY,
    binary-exact); a second controlled HOLD writes
    RUN-MANIFEST-PARTIAL-<stamp>.json + HOLD-RECORD-<stamp>.json

LINE-ENDING ERRATUM (first execution segment):
    The executed runner's exclusive_write used os.open without O_BINARY,
    so Windows CRT text mode translated LF to CRLF on disk while hashes
    were computed on LF bytes (all bundle JSONs and OpenAI pretty-printed
    raw responses; DeepSeek single-line raw responses were unaffected).
    CRLF->LF normalization is the exact inverse of that write, so G14
    verifies sha256(disk.replace(b'\\r\\n', b'\\n')) == recorded hash.
    The recorded LF hashes remain authoritative; the on-disk CRLF is a
    known text-mode variant. New artifacts are written binary-exact
    (O_BINARY), so on-disk SHA == recorded SHA from here on.
```

Default invocation is `--dry-run` (plan only, no network). `--run` is
refused unless every gate passes; `--resume` continues a controlled-HOLD
execution from the first missing run.

Endpoint paths and the freeze-record SHA pin are the two fields marked
for final confirmation at execution freeze.

Runner-freeze draft: `RUNNER-FREEZE-DRAFT.md` (created by this repair);
the actual freeze record `RUNNER-FREEZE.md` is created ONLY at runner
freeze and contains the external runner_sha256 pin. Identity verifier:
`verify_runner_identity.py`.
