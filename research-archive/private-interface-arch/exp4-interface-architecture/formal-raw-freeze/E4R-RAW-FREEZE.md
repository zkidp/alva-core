# E4R — post-hoc corrective replication raw freeze

> Date: 2026-08-29 · Status: **RAW_OUTCOME_FREEZE**
> Label: **post-hoc corrective replication / repaired-task follow-up**.
> This is a separate evidence set; it is NOT merged into the original E4
> 96-run and does not rewrite the original 54/42.

## 1. Content-addressed archive

```text
archive            : e4r-formal-raw-3f9bc340a3a7664ad561239285b8c06836dbc2cf31a11b79fa49b3b6271f8b9b.tar.zst
archive SHA-256    : 3f9bc340a3a7664ad561239285b8c06836dbc2cf31a11b79fa49b3b6271f8b9b
archive bytes      : 74440
location           : $HOME/e4-interface-architecture/formal/
contents           : e4r-run-01/ (cells 32, telemetry 32, fingerprint 32,
                     run.log, run.pid, state.json, summary.json)
                     + TASK-STATEMENTS-E4R.json
                     + QUALIFICATION-RECORD-E4R.json
                     + BLIND-REVIEW-VERDICT.md
```

## 2. Frozen facts (mechanically re-derived)

```text
cells                32
missing / duplicate  0 / 0
termination          MODEL_FINAL 21 · MAX_TOOL_STEPS 11 · HARNESS_FAILURE 0
verifier             PASS 15 · FAIL 17
model drift          0
reruns / attempt / infra-retry   0 / 1 per cell / 0
key scan             clean (no credential-like patterns)
summary              recomputed == recorded
```

## 3. Correctness matrix (PASS / 2)

| task | TEXT | TEXT_VERIFY | HYBRID | FULL_ALVA |
|---|---|---|---|---|
| A03 | 2/2 | 2/2 | 2/2 | 0/2 |
| A06 | 2/2 | 2/2 | 2/2 | 2/2 |
| A08 | 0/2 | 0/2 | 0/2 | 1/2 |
| A11 | 0/2 | 0/2 | 0/2 | 0/2 |
| total | 4/8 | 4/8 | 4/8 | 3/8 |

## 4. Freeze set (this directory)

| file | SHA-256 |
|---|---|
| `E4R-RAW-FREEZE.md` | computed at commit |
| `INTEGRITY-AUDIT-E4R.json` | computed at commit |
| `RAW-MANIFEST-E4R.json` | computed at commit |
| `SHA256SUMS-E4R` | computed at commit |
| `CORRECTNESS-MATRIX-E4R.json` | computed at commit |

## 5. No-change declaration

```text
original E4 96-run      : unchanged (archive e9ab8f4d..., 54/42)
statement text          : unchanged
compiler / core         : unchanged
preregistered gates     : unchanged
```
