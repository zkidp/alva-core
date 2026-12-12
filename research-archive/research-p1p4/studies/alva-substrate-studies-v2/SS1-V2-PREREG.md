# SS1-V2 Representation Economy Preregistration Draft

Status: `DESIGN_ONLY_DRAFT / MODEL_EXECUTION_NOT_AUTHORIZED`.

SS1-V2 tests whether a compact semantic interface reduces model-visible
interaction burden without materially reducing correctness. Verbose and
Compact arms receive identical programs, tasks, semantic atoms, model,
transactional text mutation, check/commit semantics, verifier, budgets and
termination. Only representation and interaction granularity differ.

The formal population is 120 generated fresh tasks, 15 per stratum, with three
independent sessions per arm: `120 × 2 × 3 = 720` formal sessions. Sixteen
separate pilot tasks receive two sessions per arm: 64 pilot sessions.

For task t, S(t,a) is verifier PASS count/3 and D(t)=S(t,C)-S(t,V).

```text
H0 correctness: mean D <= -0.075
H1 correctness: mean D >  -0.075

L(t) = log(Tokens(C,t)/Tokens(V,t))
H0 economy: mean L >= log(0.90)
H1 economy: mean L <  log(0.90)
```

Both one-sided paired task-level tests use nominal alpha 0.04, subject to
prospective null-boundary size validation. PASS requires both co-primary tests
and no safety failure. Provider total tokens are used once; reasoning/cached
components are never double-counted.

A positive result identifies the compact interface bundle effect. It does not
separately attribute any reduction to serialization format versus interaction
granularity.

Because V2 changes the old SS1 mutation binding from `change_field` to common
transactional text mutation, old power results are planning evidence only.
Power and primary-test size must be rerun before any V2 model call. Existing
SS1 outcomes are not V2 observations.

Task generation, membership, pilot, schedule and formal execution require
separate frozen records and authorization.
