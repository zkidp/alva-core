# SPEC-ACTIONABILITY-00 — Discovery Analysis: W2-1

```text
obligation_id          : W2-1
source                 : HELDOUT-01 phase-b/W2-OBLIGATIONS.md
                        (participle#192; bundle C02)
frozen_partial_reason  : behavioral rule checkable for concrete inputs, but
                         the "mid-construct/incomplete" boundary requires
                         parser grammar semantics not fully specified in the
                         authoritative bundle (HELDOUT-01 C1)
```

## missing_info_classes

```text
MISSING_DOMAIN_BOUNDARY   (what counts as an incomplete/mid-construct
                           structure for the target grammar)
MISSING_STATE_SPACE       (exact Incomplete/Complete state semantics and the
                           EOF transition)
```

## missing_info_statement

```text
The frozen authoritative body defines State = Incomplete|Complete and the
requirement to pause at EOF mid-construct, but does not define, for any
specific grammar, which input prefixes constitute an incomplete construct,
nor the precise state transition observable by callers.
```

## candidate_source_classes

```text
AUTHORITATIVE_TEXT, EXISTING_TEST, SCHEMA/TYPE INFORMATION,
REFERENCE_IMPLEMENTATION, REPO_METADATA
```

## per-source analysis

| source_class | semantic_role | availability | exact_frozen_location | pre_T0 | semantic_component_supplied | requires_human_inference |
|---|---|---|---|---|---|---|
| issue title/body | AUTHORITATIVE | PRE_T0_PRESENT | `HELDOUT-01 phase-a/bundles/C02/issue/issue.json` / `body.txt` | YES | State vocabulary (Incomplete/Complete) and pause-at-EOF requirement; NOT the grammar boundary | NO for what it supplies |
| comments c1-c4 | SUPPORTING_ONLY | PRE_T0_PRESENT | `.../C02/issue/comments.json` | YES | streaming-lexer discussion; no normative boundary | — (cannot complete) |
| participle repo (lexer/parser/tests) | EXECUTABLE_WITNESS / SUPPORTING_ONLY | PRE_T0_PRESENT | `.../C02/repo/tree.tar` (parser.go parseStreaming; parser_test.go TestStreamingParser) | YES | witnesses current streaming/EOF behavior for concrete grammars; NOT the normative boundary | — (cannot generalize) |
| target grammar semantics | (absent) | NOT_ESTABLISHED | — | — | none | — |

## completion_operations

```text
[ ]  (empty — no admissible completion found)
```

## completion_status

```text
NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE
```

Decision trace: COMPLETE criteria not met (no source supplies the grammar
boundary); not UNKNOWN (corpus is sufficient to adjudicate: the boundary is
genuinely absent); not PARTIAL (no identified missing component is
deterministically supplied — the repo witnesses current behavior but does
not supply the normative boundary).

## would_be_machine_actionable_after_completion

```text
PARTIAL  (concrete instances would be checkable; the general rule would
          still require grammar/domain semantics not in the frozen corpus)
```

## unresolved_information

```text
- complete grammar-boundary definition for the intended target grammar(s);
- exact Incomplete/Complete state API and EOF transition semantics.
```
