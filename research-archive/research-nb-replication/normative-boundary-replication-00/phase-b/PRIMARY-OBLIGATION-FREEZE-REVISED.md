# NORMATIVE-BOUNDARY-REPLICATION-00 — Primary Obligation Freeze (Revised)

```text
status : PRIMARY_OBLIGATIONS_FROZEN (revised)
```

## Frozen primary obligations (revised; one vote per workload)

| workload | primary obligation | statement |
|---|---|---|
| W1 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |
| W2 | W2-O3 | go-cmp v2 SortMaps/SortSlices comparator signature must be resolved (less vs compare), consistent with slices.SortFunc |
| W3 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |
| W4 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |
| W5 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |
| W6 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |

## Qualifying workloads (revised)

```text
1/6 (W2 only)
```

## Consequence

```text
maximum possible classifiable workloads = 1 < 4
=> frozen packet outcome = INSUFFICIENT_BOUNDARY_REPLICATION_EVIDENCE
   (mechanical, later phase)
```

## Not yet performed

```text
per-workload SEARCH-UNIVERSE-MANIFEST adjudication
A-F boundary classification
4/6 replication outcome derivation
```
