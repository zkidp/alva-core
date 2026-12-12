# Dataset A Third Adjudication / Frozen Consensus Instructions

```text
scope : resolve every workload listed in PRE-RESOLUTION-COMPARISON.json
count : 90 workloads
```

Read the frozen `GOLD-INPUT-MANIFEST.json`, common
`GOLD-ADJUDICATION-INSTRUCTIONS.md`, both immutable initial adjudication JSON
files, and `PRE-RESOLUTION-COMPARISON.json`. Do not consult supporting bytes,
network/live GitHub, or any experiment model output.

For every listed workload, independently apply the same title/body authority,
VALID_SEMANTIC_OBLIGATION rules 1–6, four independent gate states, C
precedence, and A/B/C/D total function. Resolve every listed disagreement
dimension. You may adopt adjudicator 1, adopt adjudicator 2, or produce a
third synthesis, but the final record must be justified from authoritative
title/body and the frozen rules—not by voting.

Produce `resolver/RESOLUTION-RECORDS.json` with exactly 90 records in input
order. Each item must contain:

- the complete final per-workload record in the same field format required by
  `GOLD-ADJUDICATION-INSTRUCTIONS.md`;
- `initial_adjudicator_1_class`, `initial_adjudicator_2_class`;
- `disagreement_dimensions` exactly matching the comparison record;
- `resolution_disposition` = `ADOPT_ADJUDICATOR_1`,
  `ADOPT_ADJUDICATOR_2`, or `THIRD_SYNTHESIS`;
- `resolution_basis` explaining how the authoritative evidence and frozen
  rules resolve the disagreement.

Do not modify either initial record. Preserve exact evidence spans, modality,
and alternative-remedy structure. `supporting_material_consulted` must remain
`NO`; `model_experiment_outputs_consulted` must be `NO`.

Also write `resolver/SUBMISSION.md` with counts, resolution dispositions,
90/90 attestation, and SHA-256 of the resolution JSON. Do not commit Git.
