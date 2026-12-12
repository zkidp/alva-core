# E4 results skeleton (draft structure, facts only)

> Status: skeleton. Numbers below are frozen facts; analysis prose and the
> architecture Discussion are deferred to the paper-writing phase.

## 1. Design

- 12 fresh tasks x 4 arms (TEXT / TEXT_VERIFY / HYBRID / FULL_ALVA) x 2
  reps = 96 runs; model gpt-5.6-luna, Responses API, reasoning=high,
  max_tool_steps=32; pinned binary; arm-blind hidden verifier.
- Primary moderator: dependent_sites (LOW/MID/HIGH stratification);
  AFFORDANCE-APPLICABLE vs NEUTRAL task classification.

## 2. Main result (as run)

| arm | PASS | rate |
|---|---:|---:|
| TEXT | 12/24 | 50.0% |
| TEXT_VERIFY | 12/24 | 50.0% |
| HYBRID | 15/24 | 62.5% |
| FULL_ALVA | 15/24 | 62.5% |

Terminations: MODEL_FINAL 84, MAX_TOOL_STEPS 12, HARNESS_FAILURE 0.

## 3. Post-hoc defect discovery (authoring)

- A03/A06/A08/A11 contained statement/checkspec/fixture inconsistencies;
  32/42 FAILs occurred on these four tasks. Causal wording is constrained
  (MODEL_FINAL cells strong evidence; MAX_TOOL_STEPS cells not attributed).
- Repaired under TASK-CONCORDANCE-REPAIR-01 (statement authoritative);
  zero-model qualification 4/4; blind concordance review PASS.

## 4. E4R (repaired-task follow-up)

| task | PASS |
|---|---:|
| A03 | 6/8 |
| A06 | 8/8 |
| A08 | 1/8 |
| A11 | 0/8 |
| total | 15/32 |

## 5. A11 concordance-corrected sensitivity

- A11 text-family 6/6 PASS under corrected evaluation; FULL 0/2.
- Corrected composite sensitivity: TEXT 18/24, TEXT_VERIFY 18/24,
  HYBRID 21/24, FULL_ALVA 18/24 (post-hoc, NOT confirmatory).

## 6. Cost

- Per verifier-PASS prompt: TEXT ~8.1k, HYBRID ~27-33k, TEXT_VERIFY
  ~45-51k, FULL_ALVA ~62-69k; FULL FAIL cells ~150-194k.

## 7. Adoption

- HYBRID adopted semantic mutations in 8/24 cells, all successful;
  benefit concentrated in set_effect (A02/A07). No unexpected adoption on
  neutral tasks.

## 8. Limitations

- Pilot scale; post-hoc corrected view; A08/A11 partially explained;
  no confirmatory top-2 experiment yet; final-state replay crosscheck
  pending.
