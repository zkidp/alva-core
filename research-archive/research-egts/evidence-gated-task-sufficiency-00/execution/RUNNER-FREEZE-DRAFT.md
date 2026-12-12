# 00A RUNNER FREEZE — DRAFT (NOT AUTHORIZED / NOT EXECUTED)

```text
status        : DRAFT — runner freeze NOT YET AUTHORIZED
authorization : (pending NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_FREEZE_AUTHORIZED)
date          : 2026-08-25
```

## What runner freeze will pin (proposal for owner review)

```text
execution/run_00a.py committed SHA-256 : <PIN_AT_FREEZE>
execution/run_00a.py local bytes       : must equal committed bytes
                                         must equal the externally
                                         frozen pin (stored in
                                         execution/RUNNER-FREEZE.md, NOT
                                         inside run_00a.py — the runner
                                         contains no self-SHA, so freezing
                                         does not modify runner bytes)
verify_runner_identity.py committed SHA : <PIN_AT_FREEZE>
execution/README.md committed SHA       : <PIN_AT_FREEZE>

Startup assertion (implemented in run_00a.py G0):
  local_file_bytes == git show HEAD:execution/run_00a.py
  committed runner SHA == runner_sha256 from committed
                         execution/RUNNER-FREEZE.md
  RUNNER-FREEZE.md contains NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_FREEZE_AUTHORIZED
  (--run fails closed if the freeze record, token, or pin is absent)
```

## Runner freeze record contents (proposal)

```text
- runner committed SHA-256 (fail-closed recompute, not trusted string)
- local-bytes == committed-bytes == pin assertion PASS
- dry-run mechanically exercised: G0-G5 + 3240-run plan identity
- static/reviewer-verified execution gates: G6-G13
  (G7/G8/G9/G10/G11/G13 cannot be dynamically PASSed by a dry run; they
  are verified by code review and, for G8, by the pre/post version-check
  artifacts at execution time)
- G8 fail-closed distinction:
    HOLD_M3_MODEL_VERSION_CHANGED       (official sources reachable,
                                         content mismatch)
    HOLD_M3_VERSION_RECHECK_UNAVAILABLE (official sources unreachable:
                                         timeout/DNS/HTTP 5xx/OS error;
                                         never recorded as a version
                                         change; failure evidence written
                                         to ds-version-check-{pre,post}-
                                         failed.json; both flow through
                                         the controlled-HOLD partial-
                                         manifest chain)
- 3240 planned-run identity PASS
- four frozen artifacts unchanged (SHA == pre-run freeze pins)
- freeze record identity unchanged (45370EBB...)
- no model request made by the freeze tooling
- run window 2026-08-24T22:15:00Z .. 2026-09-05T23:59:59Z (START revised
  by NATURALISTIC_MODEL_EVALUATION_00A_RUN_WINDOW_PRE_EXECUTION_REVISION_AUTHORIZED;
  END unchanged)
```

Until this draft is accepted and the runner is SHA-frozen, execution and
first model output remain NOT AUTHORIZED.

## Resume-capable revision (v3) — draft notes

```text
The v3 runner adds G14 explicit --resume (see execution/README.md):
  - reads RUN-MANIFEST-PARTIAL.json + HOLD-RECORD.json
  - verifies completed bundles are a prefix of the frozen 3240 plan and
    that every bundle file exists
  - skips completed runs, continues from the first missing run
  - merges partial + resumed entries into the final RUN-MANIFEST.json
    with resume provenance
  - reuses a PASS ds-version-check-pre.json (never overwrites)
  - all new artifacts exclusive-create; second HOLD writes timestamped
    partial/hold records
The fresh-start no-resume rule (G13) is preserved for --run.

When the owner approves this revision, the runner freeze record
(RUNNER-FREEZE.md) is re-issued with the new runner_sha256.
```

## Resume-source freeze binding (required at the next runner freeze)

```text
The new RUNNER-FREEZE.md must also pin the recovery source (LF-canonical
SHA256 of the exact HOLD evidence, as computed by G14 verification):

resume_source:
  partial_manifest_sha256: <LF-canonical SHA256 of RUN-MANIFEST-PARTIAL.json>
  hold_record_sha256: <LF-canonical SHA256 of HOLD-RECORD.json>
  ds_precheck_sha256: <LF-canonical SHA256 of ds-version-check-pre.json>
  completed_before_resume: 2008
  remaining_runs: 1232
  next_run: W056__deepseek_v4_flash__C2__r1.json

--resume fails closed unless the local private files match these pins
(LF-canonical), i.e., resume is bound to the exact 2008-run evidence from
the original HOLD, not to a later-edited copy.

LINE-ENDING NOTE: first-segment files exist as CRLF on disk (CRT text
mode); pins are LF-canonical because CRLF->LF is the exact inverse of the
text-mode write. Any content edit changes the LF-canonical hash.
```
