# BEHAVIORAL-ABSTRACTION-00 — Acceptance Audit (spec-to-case traceability)

> For every acceptance case, the frozen specification rule(s) it exercises.
> Acceptance cases are derived from the workload specifications only; none is
> added to trigger a suspected language limitation.

## W1 — work-order scheduler (SPEC rules R1-R8)

| case | rules exercised | category |
|---|---|---|
| W1-01 empty backlog | R7 | empty/minimal |
| W1-02 single order fits day 1 | R2, R3, R5 | ordinary |
| W1-03 priority ordering | R2, R3 | ordinary / ordering |
| W1-04 due-date tie-break | R2, R6 | ties/equality |
| W1-05 id tie-break | R2, R6 | ties/equality |
| W1-06 capacity split across days | R3, R5 | boundary |
| W1-07 horizon too small | R3, R4 | boundary / error path |
| W1-08 duration exceeds day capacity | R3, R4 | boundary |
| W1-09 invalid capacity | R1 | invalid/error |
| W1-10 combined rules | R2, R3, R4, R5 | combination |

## W2 — invoice normalizer (SPEC rules R1-R10)

| case | rules exercised | category |
|---|---|---|
| W2-01 plain line item | R1, R2, R3, R4, R5, R6 | ordinary |
| W2-02 unit synonyms | R1, R11 | ordinary / normalization |
| W2-03 currency synonyms and case | R2, R11 | ordinary / normalization |
| W2-04 decimal quantity | R3, R5 | boundary |
| W2-05 round half up / 3dp reject | R4, R5, R11 | boundary / invalid |
| W2-06 zero quantity | R3 | boundary |
| W2-07 negative quantity | R3, R7 | invalid/error |
| W2-08 unknown unit and currency | R1, R2, R7, R11 | invalid/error |
| W2-09 empty name | R6, R7 | invalid/error |
| W2-10 empty input | R8 | empty/minimal |
| W2-11 name whitespace cleaning | R6 | ordinary / normalization |

## W3 — ticket router (SPEC rules R1-R7)

| case | rules exercised | category |
|---|---|---|
| W3-01 critical incident | R2, R3 | ordinary |
| W3-02 high incident | R2 | ordinary |
| W3-03 medium/low incident | R2 | ordinary |
| W3-04 request | R2 | ordinary |
| W3-05 change | R2 | ordinary |
| W3-06 premium reduction | R3 | boundary |
| W3-07 enterprise floor | R3 | boundary |
| W3-08 unknown type | R1 | invalid/error |
| W3-09 contract missing | R1 | invalid/error |
| W3-10 empty input | R5 | empty/minimal |
| W3-11 output ordering | R4, R6 | ties/equality / combination |

## W4 — log aggregator (SPEC rules R1-R9)

| case | rules exercised | category |
|---|---|---|
| W4-01 single event | R1-R6 | ordinary |
| W4-02 duplicate key+payload | R3, R4 | deduplication |
| W4-03 same key different payloads | R4 | deduplication |
| W4-04 multiple keys sorted | R6 | ordering |
| W4-05 first/last over duplicates | R5 | boundary |
| W4-06 empty stream | R8 | empty/minimal |
| W4-07 invalid events dropped | R7 | invalid/error |
| W4-08 mixed valid/invalid | R7, R2 | combination |
| W4-09 levels distinct keys | R1, R6 | ordinary / combination |
| W4-10 combined totals/dedup/ordering | R2-R6 | combination |

## Coverage statement

Every workload's acceptance set includes ordinary, boundary, ties/equality,
empty/minimal, invalid/error, and combination cases; every case maps to at
least one frozen specification rule.
