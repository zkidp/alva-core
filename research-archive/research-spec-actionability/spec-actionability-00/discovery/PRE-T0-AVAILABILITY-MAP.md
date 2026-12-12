# SPEC-ACTIONABILITY-00 — Pre-T0 Availability Map

```text
status : FROZEN (discovery)
```

## Candidate source availability (all within the frozen pre-T0 universe)

| source class | W2-1 | W2-2 | W3-1 | W5-1 | W6-1 |
|---|---|---|---|---|---|
| AUTHORITATIVE_TEXT (issue title/body) | PRE_T0_PRESENT | PRE_T0_PRESENT | PRE_T0_PRESENT | PRE_T0_PRESENT | PRE_T0_PRESENT |
| captured comments | PRE_T0_PRESENT (supporting) | PRE_T0_PRESENT (supporting) | PRE_T0_PRESENT (supporting) | NOT_APPLICABLE (none) | PRE_T0_PRESENT (supporting) |
| repo tests | PRE_T0_PRESENT (witness) | PRE_T0_PRESENT (witness) | PRE_T0_PRESENT (witness) | PRE_T0_PRESENT (oracle for W5-1) | PRE_T0_PRESENT (no SA4023 fixture) |
| repo implementation / docs | PRE_T0_PRESENT (witness) | PRE_T0_PRESENT (witness) | PRE_T0_PRESENT (witness: util.go Indirect) | PRE_T0_PRESENT | PRE_T0_PRESENT (panic machinery) |
| STANDARD / RFC | NOT_ESTABLISHED (not referenced) | NOT_ESTABLISHED | NOT_ESTABLISHED | NOT_ESTABLISHED | NOT_ESTABLISHED (go-tools link uncaptured, supporting-only) |

## External normative sources

```text
No external normative source was captured: no obligation's frozen
authoritative corpus explicitly delegates normative semantics to an
external source. The single external URL (go-tools stub.go, W6 comment c8)
is a supporting link, not a normative delegation; it was NOT captured and
does not count as completion evidence.
```

## Availability summary

```text
admissible normative sources for missing components : 0
admissible oracle sources (EXECUTABLE_WITNESS)      : 1 (W5-1 deque_test.go)
```
