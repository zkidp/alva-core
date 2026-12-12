# Blinded nuisance-only sample-size re-estimation

The validated optional design begins with 240 paired observations. Before inspecting any arm direction, benefit and harm counts are collapsed to total discordance. A one-sided 99.5% exact Clopper-Pearson upper bound for discordance is mapped to sample size as `ceil_24(3564*q_upper)`, clamped to a predeclared minimum of 480 and maximum of 1080 pairs.

No benefit-versus-harm direction, correctness effect, or efficiency-primary effect is inspected. All internal-pilot pairs remain in the final score analysis. The rule does not enlarge the maximum design beyond the fixed balanced N and does not authorize execution. Its prospective Type-I and power simulation is frozen in `BLINDED-SSR-VALIDATION.json`.
