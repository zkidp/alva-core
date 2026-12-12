# SS2 Power Report

The selected design uses 96 paired tasks, three replicates per arm, and one
success-bearing primary contrast. It therefore requires 864 formal sessions.

At structured-arm correctness 0.65 and task correlation 0.55, simulated power
for rejecting `Delta_R <= 0.05` is:

| True repair-closure gain | Power |
|---:|---:|
| 0.05 (null boundary) | 0.0505 |
| 0.08 | 0.2454 |
| 0.10 | 0.4914 |
| 0.125 | 0.7964 |
| 0.15 (design alternative) | 0.9504 |
| 0.20 | 0.9998 |

A separate 50,000-study selected-design boundary run produced size 0.04986
(MCSE 0.00097). The full grid varies task count, replicates, baseline,
task-pair correlation, and gain. These are synthetic design inputs only.

The design is well powered for a 15-point information benefit but deliberately
does not pretend that an 8–10 point effect can be established as exceeding the
five-point minimum with high probability. The complete grid and fixed seeds
are in `derived/` and `SS2-POWER-SIMULATION.py`.
