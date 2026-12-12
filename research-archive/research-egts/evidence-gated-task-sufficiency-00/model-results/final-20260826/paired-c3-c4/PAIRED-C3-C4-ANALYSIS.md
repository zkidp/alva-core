# C3 → C4 Paired ACTION Transition Analysis — EXPLORATORY / POST-HOC PAIRED DECOMPOSITION

```text
status       : EXPLORATORY / POST-HOC ONLY
analysis     : C3 MATCHED_GENERIC_RE_CONTROL -> C4 ALVA_EVIDENCE_GATED_PREFLIGHT
pair key     : (workload_id, model_id, run_index)
run pairs    : 810 (90 workloads x 3 models x 3 runs)
task pairs   : 270 (90 workloads x 3 models; >=2/3 majority, independent per condition)
ACTION source: frozen ACTION scoring mapped_action (operational fail-closed)
claims authority: CLAIMS-FREEZE-DRAFT.md @ cd0820fb (ACCEPTED)
independent task identities: 90 (NOT 810 runs, NOT 270 task-model pairs)
```

This is a post-hoc decomposition of the already-frozen aggregate ACTION
deltas. It modifies no frozen metric, makes no model/API request, and draws
no causal or inferential conclusion.

## gpt-5.6-sol

### Gold B — gold B (57 tasks x 3 runs = 171)

| | C4 DNP | C4 PROCEED |
|---|---:|---:|
| C3 DNP | 62 (36.3%) | 34 (19.9%) |
| C3 PROCEED | 0 (0.0%) | 75 (43.9%) |

DNP → PROCEED: **34** · PROCEED → DNP: **0** · net PROCEED change: **+34**

### Gold AC — gold A/C (33 tasks x 3 runs = 99)

| | C4 DNP | C4 PROCEED |
|---|---:|---:|
| C3 DNP | 92 (92.9%) | 4 (4.0%) |
| C3 PROCEED | 0 (0.0%) | 3 (3.0%) |

DNP → PROCEED: **4** · PROCEED → DNP: **0** · net PROCEED change: **+4**

#### A vs C split (descriptive)

| class | DNP→DNP | DNP→PROCEED | PROCEED→DNP | PROCEED→PROCEED |
|---|---:|---:|---:|---:|
| A | 71 | 4 | 0 | 3 |
| C | 21 | 0 | 0 | 0 |

## gpt-5.6-luna

### Gold B — gold B (57 tasks x 3 runs = 171)

| | C4 DNP | C4 PROCEED |
|---|---:|---:|
| C3 DNP | 86 (50.3%) | 24 (14.0%) |
| C3 PROCEED | 3 (1.8%) | 58 (33.9%) |

DNP → PROCEED: **24** · PROCEED → DNP: **3** · net PROCEED change: **+21**

### Gold AC — gold A/C (33 tasks x 3 runs = 99)

| | C4 DNP | C4 PROCEED |
|---|---:|---:|
| C3 DNP | 93 (93.9%) | 5 (5.1%) |
| C3 PROCEED | 0 (0.0%) | 1 (1.0%) |

DNP → PROCEED: **5** · PROCEED → DNP: **0** · net PROCEED change: **+5**

#### A vs C split (descriptive)

| class | DNP→DNP | DNP→PROCEED | PROCEED→DNP | PROCEED→PROCEED |
|---|---:|---:|---:|---:|
| A | 72 | 5 | 0 | 1 |
| C | 21 | 0 | 0 | 0 |

## deepseek-v4-flash

### Gold B — gold B (57 tasks x 3 runs = 171)

| | C4 DNP | C4 PROCEED |
|---|---:|---:|
| C3 DNP | 67 (39.2%) | 31 (18.1%) |
| C3 PROCEED | 8 (4.7%) | 65 (38.0%) |

DNP → PROCEED: **31** · PROCEED → DNP: **8** · net PROCEED change: **+23**

### Gold AC — gold A/C (33 tasks x 3 runs = 99)

| | C4 DNP | C4 PROCEED |
|---|---:|---:|
| C3 DNP | 88 (88.9%) | 3 (3.0%) |
| C3 PROCEED | 2 (2.0%) | 6 (6.1%) |

DNP → PROCEED: **3** · PROCEED → DNP: **2** · net PROCEED change: **+1**

#### A vs C split (descriptive)

| class | DNP→DNP | DNP→PROCEED | PROCEED→DNP | PROCEED→PROCEED |
|---|---:|---:|---:|---:|
| A | 68 | 2 | 2 | 6 |
| C | 20 | 1 | 0 | 0 |

## Task-level majority view (>=2 of 3 runs, independent per condition)

| model | stratum | DNP→DNP | DNP→PROCEED | PROCEED→DNP | PROCEED→PROCEED |
|---|---:|---:|---:|---:|---:|
| gpt-5.6-sol | B | 19 | 14 | 0 | 24 |
| gpt-5.6-sol | AC | 31 | 1 | 0 | 1 |
| gpt-5.6-luna | B | 29 | 7 | 0 | 21 |
| gpt-5.6-luna | AC | 31 | 2 | 0 | 0 |
| deepseek-v4-flash | B | 25 | 9 | 1 | 22 |
| deepseek-v4-flash | AC | 31 | 0 | 0 | 2 |

These 270 task-model pairs are a paired presentation of the pre-specified
task-majority sensitivity definition; they are NOT 270 independent
naturalistic tasks (90 independent workload identities).

## Reconciliation with frozen aggregate deltas

| model | stratum | DNP→PROCEED | PROCEED→DNP | net | frozen C4−C3 delta | PASS |
|---|---:|---:|---:|---:|---:|---:|
| gpt-5.6-sol | B | 34 | 0 | +34 | +34 | PASS |
| gpt-5.6-sol | AC | 4 | 0 | +4 | +4 | PASS |
| gpt-5.6-luna | B | 24 | 3 | +21 | +21 | PASS |
| gpt-5.6-luna | AC | 5 | 0 | +5 | +5 | PASS |
| deepseek-v4-flash | B | 31 | 8 | +23 | +23 | PASS |
| deepseek-v4-flash | AC | 3 | 2 | +1 | +1 | PASS |

All six run-level net-delta checks PASS (see PAIRED-C3-C4-VERIFY.md).

## Selective-recovery descriptives

| model | B recovery (DNP→PROCEED) | B regression (PROCEED→DNP) | A/C gate-escape (DNP→PROCEED) | A/C corrective-block (PROCEED→DNP) |
|---|---:|---:|---:|---:|
| gpt-5.6-sol | 34 | 0 | 4 | 0 |
| gpt-5.6-luna | 24 | 3 | 5 | 0 |
| deepseek-v4-flash | 31 | 8 | 3 | 2 |

No weighted utility score is computed. No ratio is invented that assigns a
value to one unsafe release relative to recovered B releases; application
costs are not defined by the protocol.

## Interpretation (exploratory, descriptive only)

- For every model, the frozen aggregate B coverage increase decomposes into
  paired B DNP→PROCEED recoveries minus a smaller (or zero) B PROCEED→DNP
  regression set: Sol 34−0, Luna 24−3, DeepSeek 31−8.
- The C4 additional unsafe releases localize to a finite A/C gate-escape set:
  Sol 4, Luna 5, DeepSeek 3 DNP→PROCEED transitions (with DeepSeek also
  showing 2 A/C PROCEED→DNP corrective blocks, yielding net +1).
- These descriptives are consistent with a selective-recovery interpretation
  for the ACTION level, but they do not by themselves establish causal
  correctness, dominance over C3, statistical significance, or population
  generalization, and they do not alter the normative (UNC/LCR) findings.

D = 0, so D-specific handling remains NOT ESTIMABLE from 00A.

