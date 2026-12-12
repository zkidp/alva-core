# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase B: W2 Obligations

```text
workload   : W2
candidate  : C02 — alecthomas/participle#192
title      : Request for feature: partial parsing
bundle     : phase-a/bundles/C02 (whole-bundle DB81BD41D77F8B2B…)
hash gate  : PASS
```

## Extracted obligations

| obligation_id | statement | authoritative sources | supporting sources | source_status |
|---|---|---|---|---|
| W2-1 | The parser must support incremental/partial parsing: when input ends while a structure is incomplete (EOF mid-construct), the parser must report an "incomplete" state instead of failing as a hard error. | title; body (Description: State = Incomplete/Complete; "If it hits EOF while in the middle of parsing a structure, it pauses") | comments c1/c4 (streaming-lexer discussion); repo snapshot | SOURCE_CONSISTENT |
| W2-2 | The parser must expose a resumable parsing capability: parsing may be resumed from where it left off with additional input when the state is incomplete (Resumption semantics). | body (Description: "Resumption is something that will allow you to resume parsing with more tokens if State == Incomplete"; use-case loop) | comments c1/c4; repo snapshot | SOURCE_CONSISTENT |

## Source-disposition completeness table

| source | location | disposition |
|---|---|---|
| title | `phase-a/bundles/C02/issue/issue.json` (title) | DUPLICATE_OF:W2-1, DUPLICATE_OF:W2-2 |
| body | `phase-a/bundles/C02/issue/body.txt` | OBLIGATION:W2-1, OBLIGATION:W2-2 |
| comment c1 (alecthomas) | `phase-a/bundles/C02/issue/comments.json` | SUPPORTING_ONLY (streaming-lexer alternative) |
| comment c2 (sowelipililimute) | `phase-a/bundles/C02/issue/comments.json` | SUPPORTING_ONLY (REPL requirements) |
| comment c3 (ysmood) | `phase-a/bundles/C02/issue/comments.json` | SUPPORTING_ONLY (IDE use case) |
| comment c4 (Pastalikek65) | `phase-a/bundles/C02/issue/comments.json` | SUPPORTING_ONLY (design check-in; alternative mechanism) |
| repo snapshot | `phase-a/bundles/C02/repo/tree.tar` | SUPPORTING_ONLY |

## Dedup record

W2-1 (incomplete-state reporting) and W2-2 (resumption) are independently
violable and kept separate. Mechanism variance (ParsePartial+Resumption vs
streaming lexer) is design, not obligation semantics; the authoritative
requirement is CONSISTENT.
