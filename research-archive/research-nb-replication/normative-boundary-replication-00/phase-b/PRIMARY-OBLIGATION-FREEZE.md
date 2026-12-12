# NORMATIVE-BOUNDARY-REPLICATION-00 — Primary Obligation Freeze

```text
status : PRIMARY_OBLIGATIONS_FROZEN (Phase B)
```

## Frozen primary obligations (one vote per workload)

| workload | primary obligation | statement |
|---|---|---|
| W1 | W1-O1 | mapstructure must decode slice-of-structs / map fields (populate elements) instead of leaving them undecoded |
| W2 | W2-O1 | go-cmp v2 must treat every variable as addressable by default so pointer-operating comparers/transformers can be used |
| W3 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |
| W4 | W4-O2 | otp should provide a helper converting a user secret to base32 encoding |
| W5 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |
| W6 | — | NON_CODEABLE_FOR_BOUNDARY_REPLICATION |

## Qualifying workloads

```text
W1, W2, W4  (3/6 workloads with a frozen primary boundary obligation)
W3, W5, W6  NON_CODEABLE_FOR_BOUNDARY_REPLICATION
```

## Selection rule applied

```text
FIRST qualifying obligation in frozen authoritative order per workload
(W2: W2-O1 before W2-O3; W4: W4-O2 after non-qualifying W4-O1).
No strongest/clearest/most-informative selection.
```

## Not yet performed (frozen for later phase)

```text
per-workload SEARCH-UNIVERSE-MANIFEST adjudication
A-F boundary classification
4/6 replication outcome
```
