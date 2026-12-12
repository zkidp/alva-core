# SS2 Endpoints and Estimands

For task `t` and arm `a`, `S(a,t)` is the mean of three binary verifier results.

## Primary information-effect estimand

```text
d_R(t) = S(REPAIR_CLOSURE,t) - S(STRUCTURED_EQUIVALENT,t)
Delta_R = mean_t d_R(t)
H0: Delta_R <= 0.05
H1: Delta_R >  0.05
```

Five points is the minimum worthwhile gain and the PASS boundary. The design
alternative is 15 points. The primary test is a one-sided paired task-level t
test at alpha 0.05; PASS requires its one-sided 95% lower confidence bound to
exceed 0.05. Its power-independent utility rationale is frozen in
`SS2-SESOI-UTILITY-JUSTIFICATION.md`.

## Representation estimate

`Delta_S = mean_t[S(STRUCTURED_EQUIVALENT,t)-S(PLAIN,t)]`. Report a two-sided
95% interval and a prespecified ±0.05 equivalence assessment. This is secondary
and cannot rescue a failed primary.

Mechanistic outcomes are obligation completeness, missed and unnecessary site
counts, first-pass completeness, repair cycles, diagnostic cycles, turns,
tokens, checks, and time to first complete plan. They do not redefine PASS.

Safety failure includes information-equivalence violation, mutation-substrate
divergence, evidence corruption, automatic mutation by guidance, or a
one-sided 95% lower bound showing Arm R increases unnecessary-site edits over S
by more than 0.10 per task.

A PASS identifies the tested repair-closure bundle as a whole. It does not
identify affected-site enumeration, per-site obligations, dependency order, or
propagation scope as the causal component, and it does not establish that
semantic guidance generally works.
