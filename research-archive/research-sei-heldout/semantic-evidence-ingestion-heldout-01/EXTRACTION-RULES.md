# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Extraction Rules (Phase B)

> Obligations are extracted BEFORE the frozen interface is viewed.
> Representability must not influence the denominator.

## Source authority (frozen)

```text
authoritative:
  captured task title + task body

supporting only:
  comments
  repository snapshot
  existing tests
  implementation
```

## Extraction discipline

```text
- atomic extraction: one independently violable semantic proposition =
  one obligation;
- dedup: equivalent propositions across artifacts remain ONE obligation
  with multiple source records;
- SOURCE_CONSISTENT / SOURCE_CONFLICT / SOURCE_AMBIGUOUS preservation;
- supporting evidence never overrides authoritative evidence;
- no compiler/checker reasoning;
- no live GitHub / web / later issue state / later implementation.
```

## Per-obligation record (Phase-B only)

```text
obligation_id
obligation_statement
authoritative source(s)
supporting source(s)
exact captured evidence location
source_status
dedup provenance
```

No representability fields are coded in Phase B.

## Denominator freeze

```text
The complete obligation denominator (with per-source disposition table) is
frozen BEFORE any Phase-C1/C2 coding.
```
