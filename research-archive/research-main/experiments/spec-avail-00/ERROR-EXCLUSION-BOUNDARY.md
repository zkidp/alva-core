# SPEC-AVAIL-00 — Error-Exclusion Boundary (frozen)

## Availability vs efficacy

```text
This packet measures specification AVAILABILITY, not checking EFFICACY.
```

The read-only availability phases (obligation extraction + coding) never
claim that stronger checking would exclude real errors. Judgments such as
"the compiler would have caught this" are not part of Phases A-D.

## Decision for this packet: DEFER

```text
error-exclusion efficacy probe: DEFERRED to a future packet.
```

This packet has no separately frozen fault/error corpus, so no
error-exclusion claim is made.

## What a future error-exclusion packet would require

```text
1. a separately frozen fault set (real faults or mutation cases) per task,
2. a frozen question per fault: was the PRE_IMPLEMENTATION information
   sufficient to reject this fault?
3. a frozen decision procedure (deterministic, no human "it would catch it"
   judgments),
4. predeclared thresholds for what "sufficient" means per fault class.
```

Until such a packet exists, the only admissible statement from this line is
about availability, not efficacy.
