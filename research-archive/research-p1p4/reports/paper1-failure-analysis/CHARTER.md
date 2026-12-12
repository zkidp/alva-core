# ALVA Paper 1 Failure Analysis Charter

Status: `EXPLORATORY / POST-HOC TRAJECTORY ANALYSIS`

## Immutable inputs and exclusions

- Research start: `d2d21cc04bf8b5b1dc17cf3e9d7f2598295e9d17`.
- Evidence source: the frozen Paper 1 formal population and formal execution evidence under `studies/alva-substrate-studies-v2/formal-luna-v2`, with task membership and outcomes cross-checked against `reports/v2/formal-confirmatory-analysis`.
- No pilot-only case, discarded candidate, calibration example, or non-formal case is eligible.
- No provider/model call, formal rerun, outcome rewrite, Core modification, new treatment, confirmatory test, or post-hoc p-value is authorized.
- SS3 S08 is floor/context only and cannot support an arm-mechanism claim.

## Census rule frozen before trajectory reading

The analysis uses a census whenever the frozen records are complete:

1. RQ2 census: every formal R-arm failure session, plus the formal S-arm session with the same task identity and replicate. Results are reported for all strata and specifically for S02 and S07.
2. RQ3 census: every formal task/interleaving with a negative A-minus-G correctness contrast, plus its exact G counterpart. S08 rows remain marked `FLOOR_CONTEXT_ONLY`.
3. Success controls: for every recurring candidate pattern, use all eligible same-stratum treatment successes and matched-baseline successes available in the selected census. A pattern is called discriminating only when its failure prevalence exceeds its corresponding success-control prevalence; raw counts are always retained.

If a required match is absent or a frozen record cannot be parsed, the row is retained as `EVIDENCE_INCOMPLETE`; it is not replaced.

## Coding order and blinding

The coding scheme in `CODING-SCHEME.md` is frozen before detailed trajectory inspection. The deterministic extractor first creates event features keyed by task/session/group and ordinal without paper-level aggregate statistics. It then assigns observable codes. Only a second join adds final disposition and paired contrast.

Full blinding is not possible: tool names and recovery events disclose treatment identity, and the analyst already knows the published direction and named concentration strata. This is reported as a limitation. The procedure does not inspect hidden chain-of-thought and does not infer mental states.

## Representative-case rule

For each RQ, select at most two cases. For each of the two most frequent discriminating failure patterns, select the lexicographically smallest task identity with complete evidence. If fewer than two discriminating patterns exist, select fewer cases. Cases are anonymous and identified only by frozen task/session/group keys.

## Decision rule

- `PAPER1_FAILURE_ANALYSIS_ACTIONABLE`: at least one repeated observable code has a higher count in the relevant failures than in paired/same-stratum success controls, and the underlying event sequence is present in complete frozen evidence.
- `PAPER1_FAILURE_ANALYSIS_NO_CLEAR_MECHANISM`: no code meets that bounded rule or evidence completeness prevents the comparison.

Either disposition is acceptable. Any mechanism language remains descriptive or hypothetical.
