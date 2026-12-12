# SPEC-AVAIL-00 — Protocol (draft)

> Status: DRAFT (2026-08-23). Protocol only: no concrete workload is
> selected, no implementation artifact is inspected, no compiler or language
> change is made. Seed material (SEED.md, BASELINE-QUESTIONS.md) is preserved;
> this protocol operationalizes its terms without retroactively treating the
> illustrative rows as evidence.

## Research question

```text
When stronger semantic checking appears desirable, is the limiting factor
(1) the availability of machine-actionable semantic specification before
    implementation,
(2) the ingestion / visibility of that specification to the checking
    system, or
(3) the checking capability itself?
```

## Unit of analysis

```text
One semantic obligation:
  a correctness-relevant constraint whose violation would make an output or
  state inconsistent with the authoritative task semantics.
```

Coding proceeds bottom-up:

```text
semantic obligation -> workload -> cross-workload aggregate
```

An entire workload is never coded as a single obligation.

## Temporal boundary (frozen)

```text
T0 = moment implementation authoring begins.

PRE_IMPLEMENTATION:      artifact existed in the frozen task bundle before T0.
IMPLEMENTATION_DERIVED:  artifact first appeared at or after T0 while
                         implementation was being authored.
POST_IMPLEMENTATION:     artifact appeared only after implementation
                         correctness work began.
```

Only PRE_IMPLEMENTATION information counts toward specification
availability. No obligation may be re-classified after implementation or
tests are observed.

## Phase structure

```text
Phase A  workload selection from an 8-10 task candidate pool, using ONLY the
         frozen candidate-manifest metadata (WORKLOAD-SELECTION.md);
         selected bundles remain sealed
Phase B  obligation extraction (CODING-TAXONOMY.md, extraction discipline)
         from authoritative task semantics of the unsealed selected bundles,
         WITHOUT considering compiler checkability; extraction frozen before
         coding visibility
Phase C  per-obligation coding (representation / actionability /
         checking-system visibility / checker-relation support / test
         encoding / domain knowledge), per CODING-TAXONOMY.md
Phase D  cross-workload aggregation and diagnostic classification
         (DIAGNOSTIC-GATES.md)
```

## Checking-system baseline (frozen)

```text
All Phase-C visibility and checker-relation coding is performed against ONE
frozen checking-system baseline recorded in PROTOCOL-FREEZE.md before
candidate selection. That baseline cannot change during this packet.
```

## Measurement and replication units (frozen)

```text
Semantic obligation is the measurement unit.
Workload is the replication unit.
Pooled obligation counts alone never determine a packet-level outcome.
```

## Availability vs efficacy (frozen separation)

Phases A-D are a read-only availability audit. They do NOT claim that
stronger checking would exclude real errors. Error-exclusion efficacy is
scoped in ERROR-EXCLUSION-BOUNDARY.md and is DEFERRED for this packet.

## Non-goals (frozen)

```text
no checker implementation
no contract syntax
no refinement types
no specification DSL
no LLM requirement inference feature
no compiler/language change
no automatic conversion of natural language into formal specification
```

## Outputs at close

```text
spec-avail-00/
  SEED.md                      (seed, preserved)
  BASELINE-QUESTIONS.md        (seed, preserved)
  PROTOCOL.md                  (this file)
  CODING-TAXONOMY.md
  WORKLOAD-SELECTION.md
  DIAGNOSTIC-GATES.md
  ERROR-EXCLUSION-BOUNDARY.md
```

This packet is a diagnostic evidence packet: whatever the outcome, it
authorizes no language/compiler feature.
