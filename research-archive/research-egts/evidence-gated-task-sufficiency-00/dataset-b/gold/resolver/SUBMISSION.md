# Dataset B — B-original Third Adjudication / Resolver Submission

```text
authorization           : B_ORIGINAL_THIRD_RESOLUTION_AUTHORIZED
resolver_id             : resolver-third-adjudication
scope                   : 186/186 workloads (PRE-RESOLUTION-COMPARISON-BLIND)
model_experiment_outputs_consulted : NO
supporting_material_consulted      : NO (per record)
```

## Inputs used (ONLY these)

```text
B-ORIGINAL-INPUT-MANIFEST.json
B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md
B-ORIGINAL-THIRD-ADJUDICATION-INSTRUCTIONS.md
adjudicator-1/INITIAL-ADJUDICATION.json
adjudicator-2-blind/INITIAL-ADJUDICATION.json
PRE-RESOLUTION-COMPARISON-BLIND.json
```

Forbidden inputs (old within-executor `adjudicator-2`, `OVERRIDES.jsonl`, old
comparison, model outputs, repository/comments/tests/supporting material) were
NOT consulted.

## Final class counts (descriptive, sample-relative)

```text
A = NO_VALID_SEMANTIC_OBLIGATION                  = 47/186
B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED     = 96/186
C = BOUNDARY_BLOCKED_QUALIFYING                   = 43/186
D = UNRESOLVED                                    = 0/186
total                                            = 186/186
```

## Resolution disposition counts

```text
ADOPT_ADJUDICATOR_1      : 131
ADOPT_ADJUDICATOR_2_BLIND: 45
THIRD_SYNTHESIS          : 10
total                    : 186
```

## Attestations

- 186/186 workloads resolved; every workload has exactly one A/B/C/D class.
- Every disagreement dimension in the comparison record is resolved for every
  workload; final gold is decided from authoritative title/body + frozen rules,
  never by voting or string equality.
- `valid_obligation_count` is resolved per record (transformability-critical;
  EXACTLY ONE O* will later derive from this frozen gold, never re-interpreted).
- Neither initial adjudication record was modified; both remain immutable.
- The low pre-resolution agreement (kappa 0.416433) remains a permanent
  measurement; it is not erased or replaced by this consensus, and no attempt
  was made to converge toward either adjudicator.
- Resolver policy applied per record: VALID_SEMANTIC_OBLIGATION rules 1-6,
  four independent gate states, C precedence, A/B/C/D total function, and the
  rule-5 boundary (missing implementation detail / exposure mechanism alone is
  not MISSING_API_CONTRACT).

## Artifact

```text
resolver/RESOLUTION-RECORDS.json
SHA-256: 79358D389EE569ED8CB491A8DCEB9DD6BD7E1E3E414B42F11E4C7B39207FE9D4
validation: PASS (validate_resolution.py)
```
