# D results summary (2026-08-27)

## D2 historical sensitivity (proxies only; see D2-SENSITIVITY-OUTPUT.json)

The anonymous artifact has per-call trajectories only for t04/t07
(case-study archive); the frozen classifier's window/categories were applied
to those derived trajectories as a labeled PROXY. All archive runs reached
the churn window (P(window)=1.0).

| task | exp | n | churn proxy median | range | note |
|---|---|---|---|---|---|
| t04 | exp1 | 5 | 12 | 4-18 | low-baseline task |
| t04 | exp2 | 3 | 32 | 6-42 | |
| t07 | exp1 | 5 | 60 | 40-150 | hotspot |
| t07 | exp2 | 3 | 121 | 111-195 | hotspot |

All-8 summary aggregates (C-mode): tool_calls median spans ~67 (t04) to
~140 (t07); protocol_errors median 14-27; first_check_ok rate spans 0.09
(t01) to 0.91 (t04) -- strong between-task dispersion; verifier success
mostly near ceiling. No task was dropped; tasks without a window are
reported in the output (none in the t04/t07 archive; other tasks cannot be
scored without raw transcripts and are disclosed as such).

Planning implication (for D3): churn is heavy-tailed and heterogeneous
across tasks (t07 ~5-10x t04), so task-level paired analysis (per
D-ANALYSIS-PLAN) is appropriate; 16 tasks x 2 arms x 2 reps stays the
pre-registered target. These numbers do NOT select endpoints or tasks.

## D4 deterministic selection -- SUPERSEDED by D-AMENDMENT-01

```text
MATCHED: M01, M02, M03, M04, M05, M06, M07, M08
NEUTRAL: N01, N02, N03, N04, N05, N09, N10, N12
objective (mean |zM-zN| over 5 covariates): 0.2614
```

Covariate balance (why it was superseded):

| covariate | zM | zN | |diff| |
|---|---|---|---|
| touched_functions | +0.409 | -0.511 | 0.920 |
| modules | -0.000 | -0.378 | 0.378 |
| call_depth | -0.222 | -0.222 | 0.000 |
| mutations | -0.032 | -0.032 | 0.000 |
| loc | -0.162 | -0.153 | 0.009 |

The 8+8 subset left touched_functions at |z| = 0.92. Per D-AMENDMENT-01,
the FULL 24-task pool (12 matched + 12 neutral) is retained for the final
suite: 24 tasks x 2 arms x 2 reps = 96 runs. No selection is applied.
Matched diversity across the full pool is intrinsic: caller buckets
{0,1,2,>=3}; types {i64,string,bool,bytes}; nested (M03/M05/M10/M12);
cross-module (M06/M09/M11).

## Status

- D1 (SESOI + estimands + size): frozen in D-ANALYSIS-PLAN.md.
- D2 (sensitivity): run; proxies only; plan usage respected.
- D3 (n): 24 tasks (12+12) x 2 arms x 2 reps = 96 runs, frozen
  (D-AMENDMENT-01).
- D4: executed then superseded; the final suite retains all 24 tasks.
- C3: final suite = all 24 qualified tasks; formal freeze happens with the
  final preregistration (metadata-leakage audit at no-model rehearsal).
