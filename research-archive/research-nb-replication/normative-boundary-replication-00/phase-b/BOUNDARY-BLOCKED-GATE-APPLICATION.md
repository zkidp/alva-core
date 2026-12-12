# NORMATIVE-BOUNDARY-REPLICATION-00 — BOUNDARY_BLOCKED_GATE Application

```text
status : FROZEN (Phase B)
```

## Per-obligation missing-info labels and gate

| workload | obligation | determinately assigned labels | qualifying |
|---|---|---|---|
| W1 | W1-O1 | MISSING_DOMAIN_BOUNDARY | YES |
| W2 | W2-O1 | MISSING_API_CONTRACT | YES |
| W2 | W2-O2 | none qualifying | NO |
| W2 | W2-O3 | MISSING_API_CONTRACT | YES |
| W3 | W3-O1 | none qualifying | NO |
| W4 | W4-O1 | none qualifying | NO |
| W4 | W4-O2 | MISSING_API_CONTRACT | YES |
| W5 | W5-O1 | none qualifying | NO |
| W6 | (none) | — | — |

Qualifying set = {MISSING_DOMAIN_BOUNDARY, MISSING_API_CONTRACT,
MISSING_STATE_SPACE, MISSING_TRIGGER}; qualifies iff >= 1 determinately
assigned label is in the set. Multi-label rule applied; no label was
recorded as unresolved in this batch (every label assignment was
determinate).

## Workload gate result

```text
W1: 1 obligation, 1 qualifying  -> primary W1-O1
W2: 3 obligations, 2 qualifying -> first qualifying in frozen order = W2-O1
W3: 1 obligation, 0 qualifying  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W4: 2 obligations, 1 qualifying -> first qualifying in frozen order = W4-O2
W5: 1 obligation, 0 qualifying  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W6: 0 obligations               -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
```

## Note

```text
W3 ("Use canonical license text") and W5 (ChunkString empty-input bug) are
NON_CODEABLE despite looking task-like: their obligations are fully
determined (no missing four-class label). W6 is a help question with zero
obligations. This is the mechanical outcome of the frozen gate; no workload
was replaced.
```
