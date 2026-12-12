# E3 frozen analysis pipeline (96 formal runs)

Confirmatory analysis of the 96 formal E3 runs (DeepSeek V4-Pro-0813,
thinking=high). Executed 2026-08-28 after the evidence upload
(`e3-execution/`); no outcome was inspected before the scripts were
written.

## Reproduce

```text
python3 scripts/01_validate_evidence.py   # integrity audit (gate)
python3 scripts/02_build_run_table.py     # RUN-LEVEL.csv (96 rows)
python3 scripts/03_build_task_table.py    # TASK-LEVEL.csv (24 rows)
python3 scripts/04_primary_A1.py          # exact sign-flip (2^12)
python3 scripts/05_primary_A2.py          # exhaustive C(24,12)
python3 scripts/06_guardrail_B.py         # task-level + Clopper-Pearson
python3 scripts/07_secondary.py           # composition / efficiency / cost
python3 scripts/08_tables_figures.py      # TABLE-E3.md + figures
python3 scripts/09_bayesian_hierarchical.py  # effect magnitude + tau
python3 scripts/10_two_part_model.py      # reach + churn|reach (N03/N07/N11)
python3 scripts/11_leave_one_out.py       # LOO for A1 and A2
python3 scripts/12_sensitivity.py         # complete-case + neutral bounds
python3 scripts/13_task_moderator.py      # C1-frozen covariates x delta
python3 scripts/15_forest_moderator_figures.py  # forest + moderator figs
python3 scripts/16_bayesian_diagnostics.py  # R-hat/ESS, prior sensitivity, PPC
./reproduce.sh                            # one-command run of the above
```

Scripts read ONLY `../e3-execution/out/RUN-*` (never the defect-hold
archive) plus `../e3-execution/schedule-execution-log.jsonl` and the frozen
`../scripts/churn_classifier.py`.

`scripts/14_verifier_crosscheck.py` is server-side only (needs the frozen
Linux ALVA binary + C1 fixtures): it re-runs the hidden verifier against
the pristine fixture (must FAIL, negative control) and confirms all 96
committed states PASS. Results: `verifier-crosscheck/`.

## Outputs

```text
INTEGRITY-REPORT.md       all mechanical + provenance + 96/96 churn
                          re-derivation checks
RUN-LEVEL.csv             96 rows, one per formal run
TASK-LEVEL.csv            24 rows, one per task (analysis unit)
PRIMARY-RESULTS.json      A1, A2, Guardrail B
SECONDARY-RESULTS.json    churn composition, efficiency, correctness, cost
TABLE-E3.md               four-cell headline verdict
BAYESIAN-RESULTS.json     hierarchical model: mu, diff, tau
TWOPART-RESULTS.json      reach part + churn|reach part
LOO-RESULTS.json          leave-one-task-out for A1/A2
SENSITIVITY-RESULTS.json  complete-case + exploratory neutral bounds
MODERATOR-RESULTS.json    C1-frozen covariates x task delta
BAYESIAN-DIAGNOSTICS.json sampler convergence, prior sensitivity, PPC
ROBUSTNESS-SUMMARY.md     exploratory robustness digest
E3-INTERPRETATION.md      reframed narrative for Paper 1
verifier-crosscheck/      independent verifier negative/positive controls
figures/E3-1..E3-6        core + forest + moderator figures
```

All estimators, permutation procedures, the zero-window rule, SESOI and
the interpretation rule are exactly as frozen in
`experiment3-preregistration.md` v2.4, `D-ANALYSIS-PLAN.md` v1.1 and
`D-AMENDMENT-01.md`.
