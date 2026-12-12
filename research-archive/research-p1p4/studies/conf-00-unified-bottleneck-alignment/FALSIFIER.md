# Falsifier and No-Rescue Rule

## Primary falsifier

After complete frozen execution, if the one-sided primary test does not reject
`H0: INTERACTION <= delta_I`, record:

`T4_ACTIVE_BOTTLENECK_ALIGNMENT_NOT_SUPPORTED_BY_FORMAL_STUDY`

This includes a positive point estimate whose lower confidence bound does not
cross the meaningful-effect boundary. It also includes an underpowered result
caused by lower-than-calibrated discordance; the result is not converted to a
developmental success.

## Interpretation branches

- Primary passes and both aligned-vs-CTRL secondary contrasts are positive:
  report confirmatory support for the bounded alignment prediction and separate
  evidence of aligned end-to-end utility, with multiplicity status explicit.
- Primary passes but aligned support does not beat CTRL: report relative
  aligned-versus-misaligned advantage only; do not claim end-to-end utility gain.
- Primary fails but one aligned arm beats CTRL: report the prespecified secondary
  result only; T4 alignment remains not supported.
- Delivery, reachability, or eligibility fails: retain the intent-to-treat
  primary result and report the mechanism-gate failure; do not redefine the
  task population.

## Prohibited rescue

After formal generation or execution begins, do not:

- change bottleneck thresholds, alignment labels, `delta_I`, alpha, test,
  endpoint, budget, or model;
- remove, replace, regenerate, or reclassify a task;
- increase replicates or add a mechanism arm;
- tune support content or timing;
- subset on support consumption, compiler failure, public-verifier failure, or
  successful mutation;
- reinterpret T1–T3 as passed hypotheses; or
- use a secondary, mechanism, cost, or per-stratum result to rescue the primary.

A concrete infrastructure or evidence-integrity incident follows the frozen
incident protocol and preserves prior bytes. It does not authorize a scientific
redesign.
