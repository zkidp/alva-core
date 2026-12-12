# E4 formal 96-run — RAW OUTCOME FREEZE

> Date: 2026-08-29 · Status: **RAW_OUTCOME_FREEZE**
> Scope: immutable raw evidence freeze of the completed Experiment A
> 96-run. **Outcome analysis is HOLD** until this freeze commit exists.
> No rerun, replacement, timeout amendment, verifier/metric change, or task
> change is authorized by this record.

## 1. Content-addressed archive

```text
archive            : e4-formal-raw-e9ab8f4d14d55933deedb59417b7bb9b3ce815f2a250eca3a1f3492250265ce3.tar.zst
archive SHA-256    : e9ab8f4d14d55933deedb59417b7bb9b3ce815f2a250eca3a1f3492250265ce3
archive bytes      : 179124
location           : $HOME/e4-interface-architecture/formal/
reproducibility    : archive rebuilt twice from identical inputs -> same SHA-256
contents           : run-01/ (cells 96, telemetry 96, fingerprint 96, run.log,
                     run.pid, state.json, summary.json)
                     + PROMPT-REGISTRY.json + TASK-STATEMENTS.json
                     + EXECUTION-FREEZE-01.md
```

Per-file SHA-256 for every archived file is in `SHA256SUMS` (same directory).

## 2. Freeze set (this directory)

| file | SHA-256 |
|---|---|
| `E4-FORMAL-RAW-FREEZE.md` | computed at commit (backfilled below) |
| `RAW-MANIFEST.json` | `2BC2588CF02E36A4BC88A2D97BA3A9D9FA9A0F131FBCEED8B61A5B444E177C9C` |
| `INTEGRITY-AUDIT.json` | `6DA6ACAB53F59A92EAD6392DDC1CB9EC74A87AD8BCF4BC880650695B6CE5628F` |
| `SHA256SUMS` | `EB51F0A69FD8D09AD07D4B4414708401D97D9671E9AB6D1CFBF0DBA678AAA988` |
| `CORRECTNESS-MATRIX.json` | `AA754A9B8BFFE0CB213773BA681E65DBFED23C9417324104307816F777A7BB60` |

## 3. Frozen facts (mechanically re-derived from raw data)

```text
formal cells          96
expected cells        96
missing / duplicate  0 / 0

task pool             A01..A11 + A12R (12 tasks)
arms                  TEXT / TEXT_VERIFY / HYBRID / FULL_ALVA
reps                  2 per task-arm cell (12 x 4 x 2 = 96)

termination
  MODEL_FINAL         84
  MAX_TOOL_STEPS      12
  HARNESS_FAILURE      0

verifier
  PASS                54
  FAIL                42

model                 gpt-5.6-luna
fingerprints          unique = 1, drift = 0

raw trajectory files  96/96
telemetry files       96/96 (turn counts consistent, model consistent)
fingerprint files     96/96
verifier outputs      96/96 (recorded per cell)
provenance records    96/96 (cell_id/task/arm/rep/statement sha/input hashes)

reruns                0 (log: START=96, DONE=96, HARNESS_FAILURE=0)
attempt count         1 per cell
infra retry           0 (no retry/rerun mentions in run.log)
```

## 4. MAX_TOOL_STEPS cells (12; all verifier FAIL)

```text
A02-TEXT_VERIFY-r1   A03-FULL_ALVA-r1   A03-FULL_ALVA-r2
A03-HYBRID-r1        A04-HYBRID-r1      A07-TEXT-r2
A07-TEXT_VERIFY-r1   A07-TEXT_VERIFY-r2 A08-FULL_ALVA-r2
A10-FULL_ALVA-r1     A11-FULL_ALVA-r1   A11-FULL_ALVA-r2
```

These 12 cells are valid frozen observations (tool-step cap reached before a
model final reply); they are not harness failures and are not merged with
MODEL_FINAL cells in any analysis.

## 5. Correctness matrix (verifier PASS / total, task x arm)

| task | TEXT | TEXT_VERIFY | HYBRID | FULL_ALVA |
|---|---|---|---|---|
| A01 | 2/2 | 2/2 | 2/2 | 2/2 |
| A02 | 0/2 | 0/2 | 2/2 | 2/2 |
| A03 | 0/2 | 0/2 | 0/2 | 0/2 |
| A04 | 2/2 | 2/2 | 1/2 | 2/2 |
| A05 | 2/2 | 2/2 | 2/2 | 2/2 |
| A06 | 0/2 | 0/2 | 0/2 | 0/2 |
| A07 | 0/2 | 0/2 | 2/2 | 2/2 |
| A08 | 0/2 | 0/2 | 0/2 | 0/2 |
| A09 | 2/2 | 2/2 | 2/2 | 2/2 |
| A10 | 2/2 | 2/2 | 2/2 | 1/2 |
| A11 | 0/2 | 0/2 | 0/2 | 0/2 |
| A12R | 2/2 | 2/2 | 2/2 | 2/2 |
| total | 12/24 | 12/24 | 15/24 | 15/24 |

## 6. Integrity audit (re-derived; see `INTEGRITY-AUDIT.json`)

```text
schedule -> cell files            exact 1:1 (96/96, no missing/duplicate/extra)
task x arm x rep                  12 x 4 x 2 complete
arm schema hash                   matches frozen for all 4 arms
schema manifest                   matches frozen
binary SHA / OCI digest           one frozen identity (eeb8d437...)
model / fingerprint               one identity (gpt-5.6-luna, drift 0)
metrics.correctness == verifier   96/96 consistent
trajectory ordinals               sequential in all cells
summary.json                      recomputed == recorded
task inputs                       server task-input hashes == frozen local
                                  repo task-input hashes (12/12)
key scan                          no credential-like patterns in any
                                  archived file (refined pattern set; benign
                                  `TASK-STATEMENTS`/`<env-only>` false
                                  positives excluded and documented)
```

## 7. Known limitation (recorded, not hidden)

The harness disposes per-cell temporary workspaces by design, so **final
workspace state trees are not persisted (0/96)**. Each cell records the
arm-blind verifier output at termination (96/96) plus the full raw
trajectory and input/post projection hashes. A state-based verifier
re-derivation would require a frozen replay script (reconstructing each
cell's final state from its trajectory) and is a separate post-freeze gate;
it is not claimed by this freeze.

## 8. No-change declaration

```text
rerun of failed cells             : NO
MAX_TOOL_STEPS amendment          : NO
timeout / tool cap change         : NO
verifier change                   : NO
metric script change after run    : NO
task change after results         : NO
trajectory inspection for coding  : NO (deferred to analysis phase)
credentials in archive/logs/results: NO
```

## 9. Verdicts

```text
E4 FORMAL EXECUTION   : COMPLETE
HARNESS FAILURE       : 0
MODEL DRIFT           : 0
RAW OUTCOME FREEZE    : GO (this record)
INTEGRITY RE-DERIVATION: GO (INTEGRITY-AUDIT.json)
OUTCOME ANALYSIS      : HOLD until this freeze commit exists
RERUN / REPLACEMENT   : NOT AUTHORIZED
```
