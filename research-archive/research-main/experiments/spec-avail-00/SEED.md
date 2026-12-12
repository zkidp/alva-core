# SPEC-AVAIL-00 — Specification Availability

> Motivating question only. No checker, specification language, refinement
> type system, contract syntax, or compiler feature is designed here.

## Research question

```text
When stronger semantic checking appears desirable, is the limiting factor
checking capability or the availability of machine-actionable semantic
specification before implementation?
```

## Motivation (evidence-gated, not a feature request)

Two consecutive closed evidence cycles point away from core-language
extension:

```text
SPEC-WEIGHT-00 (CLOSED / HOLD):
  historical contract density = 0/322; the limiting factor was specification
  availability, not specification checking.

BEHAVIORAL-ABSTRACTION-00 (CLOSED / HOLD):
  0/4 qualifying behavioral-parameterization pressure; observed frictions
  were absorbable by fixed library operations.
```

The question is therefore not "what capability is missing" but:

> which semantic constraints already exist in compiler/tool-readable form,
> and which exist only in natural language, tests, calling conventions, or
> the developer's head?

## Pipeline under investigation (first stage, read-only)

```text
does the semantic information exist?
  -> where does it live?
  -> is it machine-readable before implementation?
  -> does the compiler already know it?
  -> if supplied to a checker, would it exclude real errors?
```

## Non-goals

```text
- no automatic requirement understanding;
- no checker implementation;
- no new specification language / refinement types / contract syntax;
- no compiler or language change.
```

## End state expected from this seed

```text
SPEC_AVAIL_00_READY_FOR_PROTOCOL_DESIGN
```
