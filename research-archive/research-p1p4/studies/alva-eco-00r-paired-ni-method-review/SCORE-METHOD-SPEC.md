# Paired risk-difference score methods

For observed benefit `b`, harm `h`, and total pairs `n`, let `m=b+h`, `s=b-h`, and `Delta_hat=s/n`. Under a candidate null difference `Delta_0`, the total-discordance nuisance parameter is profile-fitted under:

`p_b=(q+Delta_0)/2`, `p_h=(q-Delta_0)/2`, `p_0=1-q`.

The score statistic is:

`Z=(Delta_hat-Delta_0)/sqrt((q_hat0-Delta_0^2)/n)`.

The uncorrected candidate rejects when `Z > z_0.95`. The continuity-corrected candidate subtracts one favorable discordant-pair increment from the numerator before standardization:

`Z_CC=(Delta_hat-Delta_0-1/n)/sqrt((q_hat0-Delta_0^2)/n)`.

This is a paired marginal-risk-difference score inversion in the Tango/Newcombe family. The lower confidence limit is obtained by inversion of the same one-sided score test. Adoption is based exclusively on prospective Type-I validation over the frozen nuisance grid and worst-case required N, not on EFF-01 outcomes.
