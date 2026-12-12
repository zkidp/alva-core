# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase B: W5 Obligation Extraction

```text
workload   : W5
candidate  : C05 — samber/lo#788
title      : [v2] `ChunkString` behavior inconsistency with `Chunk` for empty input
bundle     : phase-a/bundles/C05
hash gate  : PASS
```

## Authoritative semantics (title + body)

```text
ChunkString("", 1) returns [""] while Chunk([]rune{}, 1) returns [].
Expected: both functions return empty collections for empty inputs;
ChunkString("", 1) should return [].
```

## Extracted obligations (atomic; frozen authoritative order)

### W5-O1

```text
statement:
  `ChunkString("", 1)` must return an empty slice (`[]`) for an empty
  string input, consistent with `Chunk([]rune{}, 1)` returning `[]`.

authoritative source(s): title; body (Description, Expected Behavior,
                         Actual Behavior)
supporting source(s)   : comments c1-c3; repo snapshot

missing-info labels:
  none qualifying — the condition (empty input, size 1), the expected
  outcome ([]), and the general rule (empty inputs -> empty collections)
  are all determined. No determinately missing four-class label.

gate result: DOES NOT QUALIFY
```

## Gate

```text
1 extracted obligation; 0 qualifying
-> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
```
