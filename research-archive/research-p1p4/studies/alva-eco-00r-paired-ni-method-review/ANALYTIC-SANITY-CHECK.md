# Analytic large-sample sanity check

For `X in {-1,0,+1}`, `E[X]=Delta_C` and `Var(X)=q-Delta_C^2`, where `q` is total paired discordance. At planning truth `Delta_C=0`, a large-sample approximation is:

`N approximately ((z_0.95 sqrt(q-0.05^2) + z_0.90 sqrt(q)) / 0.05)^2`.

Approximate N values are about 167, 338, 509, 680, and 1,022 for discordance 0.05, 0.10, 0.15, 0.20, and 0.30. The validated continuity-corrected score requirements are modestly larger, as expected from discreteness and finite-sample correction. The Bonferroni-CP result is substantially larger because it combines two separately conservative component bounds.

This approximation is a sanity check only and is not the confirmatory procedure.
