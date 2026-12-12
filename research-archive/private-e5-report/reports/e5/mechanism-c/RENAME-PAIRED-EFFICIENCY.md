# C4.3 - rename_entity exact-paired efficiency (TEXT vs HYBRID)

Both arms are at the correctness ceiling (120/120). Differences are exact same-candidate, same-replicate pairs (HYBRID - TEXT); negative favors HYBRID.

| Metric | Median diff | Mean diff | Fraction favoring HYBRID |
| --- | ---: | ---: | ---: |
| tokens | -10799.0 | -9583.74 | 0.683 |
| reasoning | -319.5 | -405.58 | 0.742 |
| turns | -2.0 | -2.21 | 0.633 |
| tools | -2.0 | -2.21 | 0.633 |
| checks | -1.0 | -1.13 | 0.617 |
| writes | -1.0 | -1.0 | 1.0 |
| step_cap | 0.0 | -0.01 | 0.008 |

Boundary: descriptive for this ceiling-level rename pool only; no causal generalization is claimed.
