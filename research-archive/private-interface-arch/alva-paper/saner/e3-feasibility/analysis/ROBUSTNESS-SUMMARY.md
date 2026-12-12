# E3 robustness analyses (exploratory; primary tests unchanged)

All items below are clearly post-hoc / exploratory unless marked frozen. The frozen primary tests (A1/A2/B) are in `PRIMARY-RESULTS.json` and are not modified by anything here.

## Bayesian hierarchical (09)

- mu_matched = -2.14 [-5.72, 1.41], P(mu<0) = 0.890
- mu_neutral = 1.06 [-3.16, 5.03]
- matched - neutral = -3.20 [-8.74, 2.11], P(diff<0) = 0.881
- between-task heterogeneity tau = 6.05 [4.34, 8.06]
- new matched task: delta = -2.04 [-14.44, 10.56], P(<0) = 0.634

## Bayesian diagnostics / prior sensitivity / PPC (16)

- Sampler: split-R-hat mu_m 1.0005 / mu_n 1.0002 / tau 1.0001; bulk ESS >= 8788; acceptance 0.41
- Prior sensitivity: tau median 5.82..6.11; P(mu_matched<0) 0.892..0.905 across 5 priors (not prior-dominated)
- PPC: mean two-sided ppp = 0.995; SD two-sided ppp = 0.677 (no misfit)

## Two-part reachability / churn (10)

- matched: reach LOW 0.962 / HIGH 0.962 (P(HIGH>LOW)=0.500); churn|reach LOW 11.00 / HIGH 8.83
- neutral: reach LOW 0.731 / HIGH 0.615 (P(HIGH>LOW)=0.347); churn|reach LOW 5.23 / HIGH 6.75

## Leave-one-task-out (11)

- A1 LOO mean range: -2.909 .. -0.955; p range: 0.1592 .. 0.5645
- A2 LOO statistic range: -4.292 .. -1.917; p range: 0.1205 .. 0.4535

## Complete-case sensitivity (12)

- Strict complete-case (2/2 windows both arms): A1 mean = -2.1666666666666665 (n=12); A2 = -6.166666666666666
- Neutral-bounds A2 range: [-1.250, -6.000] (exploratory; no imputation in primary)

## Blinded task moderator (13)

- fan-out x delta Spearman rho = -0.373 (p = 0.096, n = 21)
- matched-only fan-out rho = -0.521

## Independent verifier cross-check (14, server)

- Negative control (pristine fixture FAILS): 24/24
- Positive control (committed states PASS): 96/96
