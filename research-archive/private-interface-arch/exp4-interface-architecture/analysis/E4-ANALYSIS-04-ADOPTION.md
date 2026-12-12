# E4 layer 4 — HYBRID semantic-affordance adoption

24 HYBRID cells. Mutation affordances = {migrate_signature, rename_entity,
set_effect}; discovery affordances = {applicable_operations,
describe_operation} (reported descriptively).

## Aggregate

```text
cells with any mutation-affordance attempt   8 / 24
cells with any mutation-affordance success   8 / 8 attempts
verifier PASS rate with successful adoption  6/8 = 75%
verifier PASS rate without any mutation attempt  9/16 = 56.25%
neutral-task unexpected mutation adoption    0 / 12 cells
```

## Per-task adoption (HYBRID)

| task | class | op | adopted cells | pass | adopted-cell PASS |
|---|---|---|---:|---:|---:|
| A01 | NEUTRAL | — | 0/2 | 2 | — |
| A02 | APPLICABLE | set_effect | 2/2 (before text edit) | 2 | 2/2 |
| A03 | NEUTRAL | — | 0/2 | 0 | — |
| A04 | NEUTRAL | — | 0/2 | 1 | — |
| A05 | APPLICABLE | migrate_signature | 0/2 | 2 | — |
| A06 | APPLICABLE | rename_entity | 2/2 (before text edit) | 0 | 0/2 |
| A07 | APPLICABLE | set_effect | 2/2 (before text edit, 3 calls each) | 2 | 2/2 |
| A08 | NEUTRAL | — | 0/2 | 0 | — |
| A09 | APPLICABLE | rename_entity | 2/2 (before text edit) | 2 | 2/2 |
| A10 | APPLICABLE | migrate_signature | 0/2 | 2 | — |
| A11 | NEUTRAL | — | 0/2 | 0 | — |
| A12R | NEUTRAL | — | 0/2 | 2 | — |

## Mechanism-relevant observations (descriptive)

- HYBRID's entire applicable-task advantage over TEXT comes from
  **A02/A07, both set_effect tasks, with 4/4 adopted-and-PASS**.
- `rename_entity` adoption did **not** rescue A06 (2/2 adopted, 0/2 PASS)
  but did accompany A09's 2/2 PASS (TEXT also passed A09 2/2).
- `migrate_signature` was never adopted (A05/A10), yet both tasks passed
  2/2 via plain text edits.
- No neutral task used a mutation affordance (discovery-only calls on some
  neutral cells; no mutation).

These facts do not yet attribute the A02/A07 effect to affordance value vs
task/tool coincidence; that question belongs to the POST-HOC EXPLORATORY
phase.
