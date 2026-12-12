# SPEC-ACTIONABILITY-00 — Discovery Analysis: W2-2

```text
obligation_id          : W2-2
source                 : HELDOUT-01 phase-b/W2-OBLIGATIONS.md
                        (participle#192; bundle C02)
frozen_partial_reason  : resumption behavior checkable for concrete chunked
                         inputs, but the general rule and API shape are not
                         fully determined by the authoritative material
                         (HELDOUT-01 C1)
```

## missing_info_classes

```text
MISSING_API_CONTRACT       (the exact resumption interface/state handle)
MISSING_DOMAIN_BOUNDARY    (grammar semantics for checkpointing mid-parse)
MISSING_STATE_SPACE        (parse-state representation for resume)
```

## missing_info_statement

```text
The authoritative body requires a resumable parsing capability but does not
define the resumption API contract, the checkpoint state representation, or
how mid-parse state is captured for a given grammar.
```

## candidate_source_classes

```text
AUTHORITATIVE_TEXT, EXISTING_TEST, REFERENCE_IMPLEMENTATION, REPO_METADATA
```

## per-source analysis

| source_class | semantic_role | availability | exact_frozen_location | pre_T0 | semantic_component_supplied | requires_human_inference |
|---|---|---|---|---|---|---|
| issue title/body | AUTHORITATIVE | PRE_T0_PRESENT | `.../C02/issue/issue.json` / `body.txt` | YES | requirement (resume with more tokens); NOT the API contract | NO for what it supplies |
| comments c1-c4 | SUPPORTING_ONLY | PRE_T0_PRESENT | `.../C02/issue/comments.json` | YES | streaming-lexer alternative; design check-in; no API contract | — |
| participle repo | EXECUTABLE_WITNESS / SUPPORTING_ONLY | PRE_T0_PRESENT | `.../C02/repo/tree.tar` (parser.go parseStreaming; parser_test.go TestStreamingParser) | YES | witnesses current streaming parser; NO resume API exists | — (cannot complete) |

## completion_operations

```text
[ ]  (empty — no admissible completion found)
```

## completion_status

```text
NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE
```

Decision trace: no source supplies the resume API contract or checkpoint
semantics; corpus is sufficient to adjudicate absence; not PARTIAL (no
identified missing component deterministically supplied).

## would_be_machine_actionable_after_completion

```text
PARTIAL
```

## unresolved_information

```text
- resumption API contract and checkpoint state representation;
- grammar-dependent mid-parse checkpoint semantics.
```
