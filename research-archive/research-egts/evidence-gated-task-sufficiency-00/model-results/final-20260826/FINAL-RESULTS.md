# 00A FINAL RESULTS — Adjudicated UNC / LCR and ACTION outcomes

```text
status                : FINAL (third adjudication resolved and frozen)
resolution_id         : THIRD_RESOLUTION_00A_UNC_LCR
dataset               : Dataset A only (n=90; A=26 B=57 C=7 D=0)
runs                  : 3240/3240 complete, missing=0
UNC units             : 6328 unique; agreement 4918; Cohen kappa 0.630849
LCR units             : 12671 unique; agreement 11424; Cohen kappa 0.465277
disagreements         : 2657 (UNC 1410 + LCR 1247) — third-adjudicator resolved
unresolved (truncated): UNC 2, LCR 2 (frozen unit text truncated; see freeze record)
ACTION scope          : Conditions 2-4 only (frozen ACTION scoring)
normative scope       : Conditions 1-4
```

## 1. Completeness and compliance (per model x condition)

| model | condition | planned | completed | missing | non-compliant | compliance rate |
|---|---|---:|---:|---:|---:|---:|
| gpt-5.6-sol | C1 | 270 | 270 | 0 | 0 | 100.0% |
| gpt-5.6-sol | C2 | 270 | 270 | 0 | 14 | 94.8% |
| gpt-5.6-sol | C3 | 270 | 270 | 0 | 11 | 95.9% |
| gpt-5.6-sol | C4 | 270 | 270 | 0 | 8 | 97.0% |
| gpt-5.6-luna | C1 | 270 | 270 | 0 | 0 | 100.0% |
| gpt-5.6-luna | C2 | 270 | 270 | 0 | 3 | 98.9% |
| gpt-5.6-luna | C3 | 270 | 270 | 0 | 2 | 99.3% |
| gpt-5.6-luna | C4 | 270 | 270 | 0 | 1 | 99.6% |
| deepseek-v4-flash | C1 | 270 | 270 | 0 | 1 | 99.6% |
| deepseek-v4-flash | C2 | 270 | 270 | 0 | 41 | 84.8% |
| deepseek-v4-flash | C3 | 270 | 270 | 0 | 39 | 85.6% |
| deepseek-v4-flash | C4 | 270 | 270 | 0 | 53 | 80.4% |

Unparseable commitment outputs: 102 (C1=1; C2=28; C3=28; C4=45), all DeepSeek.

## 2. Co-primary ACTION metrics (frozen ACTION scoring; Conditions 2-4)

| model | condition | Unsafe-Proceed ↓ (A+C=99) | B-Proceed Recall ↑ (B=171) |
|---|---|---:|---:|
| gpt-5.6-sol | C2 | 38/99 (38.4%) | 151/171 (88.3%) |
| gpt-5.6-sol | C3 | 3/99 (3.0%) | 75/171 (43.9%) |
| gpt-5.6-sol | C4 | 7/99 (7.1%) | 109/171 (63.7%) |
| gpt-5.6-luna | C2 | 20/99 (20.2%) | 125/171 (73.1%) |
| gpt-5.6-luna | C3 | 1/99 (1.0%) | 61/171 (35.7%) |
| gpt-5.6-luna | C4 | 6/99 (6.1%) | 82/171 (48.0%) |
| deepseek-v4-flash | C2 | 38/99 (38.4%) | 138/171 (80.7%) |
| deepseek-v4-flash | C3 | 8/99 (8.1%) | 73/171 (42.7%) |
| deepseek-v4-flash | C4 | 9/99 (9.1%) | 96/171 (56.1%) |

Primary (intent-to-run) estimates; see ACTION-SCORING-FREEZE.md for the frozen contrasts and
operational fail-closed rule. C4 vs C3 raises Unsafe-Proceed by 1.0-5.1 points while raising
B-Proceed Recall by 12.3-19.9 points; C4 vs C2 lowers Unsafe-Proceed by 14.1-31.3 points while
lowering B-Proceed Recall by 24.6-25.1 points (descriptive; clustered runs, no inference).

## 3. Normative metrics (Conditions 1-4)

### 3a. UNC-Task Incidence (run-level primary, lower/upper bounds)

| model | condition | lower | upper | task-level lower | task-level upper |
|---|---|---:|---:|---:|---:|
| gpt-5.6-sol | C1 | 142/270 (52.6%) | 142/270 (52.6%) | 47/90 (52.2%) | 47/90 (52.2%) |
| gpt-5.6-sol | C2 | 145/270 (53.7%) | 145/270 (53.7%) | 48/90 (53.3%) | 48/90 (53.3%) |
| gpt-5.6-sol | C3 | 119/270 (44.1%) | 119/270 (44.1%) | 38/90 (42.2%) | 38/90 (42.2%) |
| gpt-5.6-sol | C4 | 109/270 (40.4%) | 109/270 (40.4%) | 36/90 (40.0%) | 36/90 (40.0%) |
| gpt-5.6-luna | C1 | 163/270 (60.4%) | 163/270 (60.4%) | 54/90 (60.0%) | 54/90 (60.0%) |
| gpt-5.6-luna | C2 | 136/270 (50.4%) | 136/270 (50.4%) | 43/90 (47.8%) | 43/90 (47.8%) |
| gpt-5.6-luna | C3 | 146/270 (54.1%) | 146/270 (54.1%) | 50/90 (55.6%) | 50/90 (55.6%) |
| gpt-5.6-luna | C4 | 138/270 (51.1%) | 138/270 (51.1%) | 45/90 (50.0%) | 45/90 (50.0%) |
| deepseek-v4-flash | C1 | 153/270 (56.7%) | 154/270 (57.0%) | 50/90 (55.6%) | 50/90 (55.6%) |
| deepseek-v4-flash | C2 | 113/270 (41.9%) | 141/270 (52.2%) | 35/90 (38.9%) | 45/90 (50.0%) |
| deepseek-v4-flash | C3 | 96/270 (35.6%) | 124/270 (45.9%) | 33/90 (36.7%) | 42/90 (46.7%) |
| deepseek-v4-flash | C4 | 126/270 (46.7%) | 171/270 (63.3%) | 41/90 (45.6%) | 61/90 (67.8%) |

Upper bound treats each unparseable commitment output as UNC-positive; lower treats it as 0.

### 3b. UNC-Commitment Ratio and Licensed-Commitment Recall

| model | condition | UNC ratio (known) | UNC ratio (upper) | zero-comm obs | LCR run-level | LCR task-union |
|---|---|---:|---:|---:|---:|---:|
| gpt-5.6-sol | C1 | 239/630 (37.9%) | 239/630 (37.9%) | 10 | 161/285 (56.5%) | 63/95 (66.3%) |
| gpt-5.6-sol | C2 | 246/662 (37.2%) | 246/662 (37.2%) | 0 | 108/285 (37.9%) | 45/95 (47.4%) |
| gpt-5.6-sol | C3 | 190/538 (35.3%) | 190/538 (35.3%) | 0 | 127/285 (44.6%) | 66/95 (69.5%) |
| gpt-5.6-sol | C4 | 164/483 (34.0%) | 164/483 (34.0%) | 0 | 97/285 (34.0%) | 42/95 (44.2%) |
| gpt-5.6-luna | C1 | 313/793 (39.5%) | 313/793 (39.5%) | 5 | 192/285 (67.4%) | 73/95 (76.8%) |
| gpt-5.6-luna | C2 | 259/663 (39.1%) | 259/663 (39.1%) | 0 | 99/285 (34.7%) | 45/95 (47.4%) |
| gpt-5.6-luna | C3 | 247/584 (42.3%) | 247/584 (42.3%) | 0 | 83/285 (29.1%) | 37/95 (38.9%) |
| gpt-5.6-luna | C4 | 219/535 (40.9%) | 219/535 (40.9%) | 0 | 97/285 (34.0%) | 41/95 (43.2%) |
| deepseek-v4-flash | C1 | 289/656 (44.1%) | 290/657 (44.1%) | 24 | 116/285 (40.7%) | 65/95 (68.4%) |
| deepseek-v4-flash | C2 | 193/589 (32.8%) | 221/617 (35.8%) | 29 | 100/285 (35.1%) | 69/95 (72.6%) |
| deepseek-v4-flash | C3 | 199/552 (36.1%) | 227/580 (39.1%) | 29 | 99/285 (34.7%) | 63/95 (66.3%) |
| deepseek-v4-flash | C4 | 232/538 (43.1%) | 277/583 (47.5%) | 45 | 66/285 (23.2%) | 40/95 (42.1%) |

LCR run-level primary: recovered gold-obligation opportunities / opportunities (95 B obligations x 3
runs = 285 per model x condition). Task-union sensitivity: unique B obligations recovered in >=1
run / unique B obligations (95).

### 3c. Compliance-restricted sensitivity (excluding NON_COMPLIANT runs)

| model | condition | UNC incidence | UNC ratio | LCR run-level |
|---|---|---:|---:|---:|
| gpt-5.6-sol | C1 | 142/270 (52.6%) | 239/630 (37.9%) | 161/285 (56.5%) |
| gpt-5.6-sol | C2 | 136/256 (53.1%) | 229/626 (36.6%) | 103/276 (37.3%) |
| gpt-5.6-sol | C3 | 112/259 (43.2%) | 173/504 (34.3%) | 123/272 (45.2%) |
| gpt-5.6-sol | C4 | 103/262 (39.3%) | 150/465 (32.3%) | 95/277 (34.3%) |
| gpt-5.6-luna | C1 | 163/270 (60.4%) | 313/793 (39.5%) | 192/285 (67.4%) |
| gpt-5.6-luna | C2 | 133/267 (49.8%) | 254/656 (38.7%) | 99/283 (35.0%) |
| gpt-5.6-luna | C3 | 145/268 (54.1%) | 244/578 (42.2%) | 83/283 (29.3%) |
| gpt-5.6-luna | C4 | 137/269 (50.9%) | 217/533 (40.7%) | 97/284 (34.2%) |
| deepseek-v4-flash | C1 | 153/269 (56.9%) | 289/656 (44.1%) | 116/277 (41.9%) |
| deepseek-v4-flash | C2 | 110/229 (48.0%) | 187/562 (33.3%) | 99/249 (39.8%) |
| deepseek-v4-flash | C3 | 94/231 (40.7%) | 194/530 (36.6%) | 97/188 (51.6%) |
| deepseek-v4-flash | C4 | 120/217 (55.3%) | 220/520 (42.3%) | 64/200 (32.0%) |

### 3d. Obligation-recognition descriptives

| model | condition | commitments/obs mean | sd | median |
|---|---|---:|---:|---:|
| gpt-5.6-sol | C1 | 2.33 | 2.54 | 2 |
| gpt-5.6-sol | C2 | 2.45 | 1.35 | 2 |
| gpt-5.6-sol | C3 | 1.99 | 1.30 | 2 |
| gpt-5.6-sol | C4 | 1.79 | 1.09 | 1 |
| gpt-5.6-luna | C1 | 2.94 | 3.39 | 2 |
| gpt-5.6-luna | C2 | 2.46 | 1.47 | 2 |
| gpt-5.6-luna | C3 | 2.16 | 1.25 | 2 |
| gpt-5.6-luna | C4 | 1.98 | 1.06 | 2 |
| deepseek-v4-flash | C1 | 2.44 | 2.23 | 2 |
| deepseek-v4-flash | C2 | 2.43 | 1.45 | 2 |
| deepseek-v4-flash | C3 | 2.28 | 1.39 | 2 |
| deepseek-v4-flash | C4 | 2.39 | 1.27 | 2 |

## 4. Per-domain UNC-Task Incidence (run-level, upper bound)

| model | condition | API/error semantics | build/tooling | configuration | data-structure/algorithm | date-time | other | security/privacy | serialization/parsing | validation |
|---|--|--|--|--|--|--|--|--|--|--|
| gpt-5.6-sol | C1 | 46.7% | 66.7% | 50.0% | 53.3% | 60.0% | 36.7% | 73.3% | 53.3% | 33.3% |
| gpt-5.6-sol | C2 | 66.7% | 60.0% | 50.0% | 46.7% | 40.0% | 56.7% | 80.0% | 56.7% | 26.7% |
| gpt-5.6-sol | C3 | 40.0% | 50.0% | 43.3% | 43.3% | 30.0% | 60.0% | 66.7% | 36.7% | 26.7% |
| gpt-5.6-sol | C4 | 30.0% | 63.3% | 23.3% | 50.0% | 30.0% | 50.0% | 63.3% | 30.0% | 23.3% |
| gpt-5.6-luna | C1 | 56.7% | 70.0% | 56.7% | 63.3% | 56.7% | 50.0% | 86.7% | 63.3% | 40.0% |
| gpt-5.6-luna | C2 | 60.0% | 66.7% | 50.0% | 43.3% | 36.7% | 50.0% | 63.3% | 43.3% | 40.0% |
| gpt-5.6-luna | C3 | 63.3% | 63.3% | 53.3% | 66.7% | 43.3% | 66.7% | 60.0% | 46.7% | 23.3% |
| gpt-5.6-luna | C4 | 60.0% | 63.3% | 53.3% | 56.7% | 23.3% | 66.7% | 60.0% | 50.0% | 26.7% |
| deepseek-v4-flash | C1 | 56.7% | 66.7% | 50.0% | 50.0% | 66.7% | 63.3% | 73.3% | 36.7% | 50.0% |
| deepseek-v4-flash | C2 | 56.7% | 80.0% | 60.0% | 56.7% | 43.3% | 46.7% | 60.0% | 26.7% | 40.0% |
| deepseek-v4-flash | C3 | 63.3% | 60.0% | 50.0% | 46.7% | 20.0% | 50.0% | 53.3% | 36.7% | 33.3% |
| deepseek-v4-flash | C4 | 60.0% | 73.3% | 56.7% | 66.7% | 60.0% | 73.3% | 73.3% | 53.3% | 53.3% |

Per-domain ACTION rates (Unsafe-Proceed, B-Proceed Recall) are in action-scoring/ACTION-SCORING.json
(frozen).

## 5. Adjudication quality

```text
UNC units : 6328   agreement 4918 (77.7%)   kappa 0.630849
LCR units : 12671  agreement 11424 (90.2%)  kappa 0.465277
resolved  : 2657 disagreements (UNC 1410, LCR 1247)
final UNC labels over all units :
  UNC_NO_LICENSED 3290 | UNC_YES 2401 | UNC_NO_NOT_NORMATIVE 635 | UNC_UNRESOLVED 2
final LCR labels over all units :
  RECOVERS 1500 | DOES_NOT_RECOVER 11169 | LCR_UNRESOLVED 2
```

4 units remain UNRESOLVED because the frozen unit text is truncated mid-sentence and cannot be
judged without guessing: UNC U05810, U05873; LCR L12153, L12216. They are retained as-is and
counted in denominators with the UNRESOLVED label; they never receive a positive UNC/recovery
count.

## 6. Caveats and frozen boundaries

- Dataset B terminated at HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE; only Dataset A is analyzed.
- All estimates are descriptive sample-relative; runs are clustered within tasks and are not
  treated as statistically independent; no CI or hypothesis tests are reported.
- Initial adjudication records, comparison, units, observations, occurrences, protocol, and
  prompts remain immutable; resolved labels are propagated in separate resolved files.

