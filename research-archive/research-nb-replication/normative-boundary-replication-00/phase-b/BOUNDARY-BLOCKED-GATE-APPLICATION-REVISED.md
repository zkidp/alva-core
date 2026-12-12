# NORMATIVE-BOUNDARY-REPLICATION-00 — BOUNDARY_BLOCKED_GATE Application (Revised)

```text
status : FROZEN (erratum applied)
```

## Per-obligation labels and gate (revised)

| workload | obligation | determinately assigned labels | qualifying |
|---|---|---|---|
| W1 | (none valid) | — | — |
| W2 | W2-O1 | none qualifying | NO |
| W2 | W2-O2 | none qualifying | NO |
| W2 | W2-O3 | MISSING_API_CONTRACT | YES |
| W3 | W3-O1 | none qualifying | NO |
| W4 | W4-O1 | none qualifying | NO |
| W5 | W5-O1 | none qualifying | NO |
| W6 | (none) | — | — |

## Workload gate result (revised)

```text
W1: 0 valid obligations          -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W2: 3 obligations, 1 qualifying  -> primary W2-O3
W3: 1 obligation, 0 qualifying   -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W4: 1 valid obligation, 0 qual.  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W5: 1 obligation, 0 qualifying   -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W6: 0 obligations                -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
```

## Note

```text
Only W2 produces a qualifying primary obligation (W2-O3). W1's inferred
obligation and W4's split helper obligation were invalidated by the
semantic extraction erratum. No workload replaced.
```
