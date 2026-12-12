# NORMATIVE-BOUNDARY-AVAILABILITY-00 — Boundary Classification Application (Revised)

```text
status : FROZEN (erratum applied)
```

## Per-obligation classification (revised)

| obligation | blocking boundary | boundary_class |
|---|---|---|
| W2-1 | grammar-dependent "incomplete/mid-construct" + Incomplete state | BOUNDARY_PARTIALLY_SPECIFIED |
| W2-2 | resume API contract + checkpoint semantics | BOUNDARY_PARTIALLY_SPECIFIED |
| W3-1 | driver.Valuer unwrapping rule | BOUNDARY_EXISTS_BUT_UNLINKED |

## Per-obligation counts (revised)

```text
BOUNDARY_ALREADY_SURFACED                   : 0
BOUNDARY_EXISTS_BUT_UNLINKED                : 1  (W3-1)
BOUNDARY_PARTIALLY_SPECIFIED                : 2  (W2-1, W2-2)
BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE   : 0
BOUNDARY_AUTHORITY_AMBIGUOUS                : 0
UNKNOWN                                     : 0
```

## Decision traces (revised)

```text
W2-1: A NO; B NO; C YES (authoritative issue body supplies Incomplete/
      Complete state vocabulary and the pause-at-EOF requirement; the
      grammar-dependent boundary remains unspecified) -> PARTIALLY_SPECIFIED

W2-2: A NO; B NO; C YES (authoritative issue body supplies resumability
      with additional input; exact API/checkpoint/grammar semantics remain
      unspecified) -> PARTIALLY_SPECIFIED

W3-1: A NO; B YES (README §sql.Valuer + util.go doc comment supply the
      complete rule; issue does not surface it) -> EXISTS_BUT_UNLINKED
```
