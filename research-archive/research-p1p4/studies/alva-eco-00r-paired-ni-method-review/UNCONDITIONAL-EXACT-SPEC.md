# Unconditional exact paired NI specification

For each pair define `X=+1` for benefit, `X=-1` for harm, and `X=0` for concordance. The test orders tables by `S=sum(X)` and rejects large `S`.

At the null boundary `Delta_C=-0.05`, total discordance `q` is a nuisance parameter and the trinomial probabilities are `(benefit, harm, concordant)=((q-0.05)/2,(q+0.05)/2,1-q)`. For each sample size, the smallest integer critical value is chosen whose exact trinomial tail is at most `0.05` after nuisance maximization. The distribution of `S` is evaluated by coefficient extraction from the trinomial probability-generating function. Nuisance maximization uses a deterministic `0.005` grid over the full feasible domain and bounded scalar maximization around the five largest grid values.

The corresponding one-sided lower confidence bound is defined by inversion: it is the supremum null value not rejected by the same nuisance-maximized exact tail procedure. The implementation is reproducible in `paired_ni_methods.py`.

This construction is valid but deliberately uses a simple sum ordering. It is not selected merely because it is exact; its worst-case power determines selection.
