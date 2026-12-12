# SPEC-AVAIL-00 — Coding Taxonomy (per-obligation)

> Freeze the extraction procedure and taxonomy BEFORE inspecting selected
> tasks. Coding happens bottom-up: obligation -> workload -> aggregate.

## Obligation extraction discipline

```text
1. Extract obligations from authoritative task semantics ONLY.
2. Do NOT consider whether the current compiler can check an obligation.
3. Extraction is frozen (commit + hashes) before any visibility /
   actionability coding begins.
4. This ordering prevents "extract only what the compiler happens to know."
```

## Obligation atomicity and deduplication

```text
An obligation is atomic iff it expresses one independently violable
semantic proposition.

SPLIT when:
- one semantic proposition can be violated while the other remains satisfied.

DO NOT SPLIT merely because:
- the proposition mentions multiple fields;
- multiple examples/tests exercise the same proposition;
- the same rule appears in multiple artifacts.

DEDUPLICATE when:
- multiple artifacts express the same semantic proposition.

Equivalent occurrences remain ONE obligation with multiple source records.
```

## Source status and conflict policy

```text
source_status:
  SOURCE_CONSISTENT
  SOURCE_CONFLICT
  SOURCE_AMBIGUOUS

SOURCE_CONFLICT:
  two or more authoritative pre-T0 artifacts impose incompatible semantics.

SOURCE_AMBIGUOUS:
  authoritative material does not determine one obligation unambiguously.

For SOURCE_CONFLICT / SOURCE_AMBIGUOUS:
  - preserve the obligation and all source evidence;
  - do not choose a preferred interpretation after inspection;
  - exclude it from positive dominance numerators;
  - report it separately;
  - do not silently repair the source bundle.

A supporting source never overrides an authoritative source.
```

## Per-obligation record

```text
obligation_id
obligation_statement
authoritative source(s)          [1..n]
supporting source(s)             [0..n]
source_status                    SOURCE_CONSISTENT | SOURCE_CONFLICT |
                                 SOURCE_AMBIGUOUS
earliest availability class      PRE_IMPLEMENTATION | IMPLEMENTATION_DERIVED |
                                 POST_IMPLEMENTATION
per-source representation        source -> COMPILER_NATIVE |
                                 STRUCTURED_EXTERNAL | EXECUTABLE_ORACLE |
                                 NATURAL_LANGUAGE | EXAMPLE_ONLY |
                                 DOMAIN_ONLY

machine_actionable_pre_T0:       YES | PARTIAL | NO
checking_system_visible_pre_T0:  YES | PARTIAL | NO
current_checker_relation_support:YES | PARTIAL | NO
acceptance_or_test_encodes_it:   YES | PARTIAL | NO
domain_knowledge_required:       YES | PARTIAL | NO
```

Representation is coded per source; the obligation-level actionability fields
then aggregate over its sources.

## Definitions (frozen)

```text
machine-actionable:
  information whose semantic content can be deterministically consumed as a
  checking predicate / relation / oracle without a human supplying the
  missing domain rule.

checking_system_visible_pre_T0:
  the complete machine-actionable semantic content is available to the
  current checking system without adding a new ingestion/interface path.

current_checker_relation_support:
  the current checker has a checking relation/rule capable of expressing the
  obligation once its semantic content is visible.

  This field describes capability presence only.
  It does NOT claim that real faults would be rejected.

acceptance_or_test_encodes_it:
  the obligation is asserted by a frozen pre-T0 test/acceptance artifact
  (encoding is not necessarily generalizable to a specification).

domain_knowledge_required:
  correctly applying the obligation needs semantics outside the task bundle
  (expert knowledge, conventions, external rules).
```

## Bottleneck coding (mutually distinct)

```text
AVAILABILITY_BLOCKED:
  machine_actionable_pre_T0 = NO

INGESTION_BLOCKED:
  machine_actionable_pre_T0 = YES
  checking_system_visible_pre_T0 = NO

CHECKING_CAPABILITY_BLOCKED:
  machine_actionable_pre_T0 = YES
  checking_system_visible_pre_T0 = YES
  current_checker_relation_support = NO

CURRENTLY_SUPPORTED:
  all three = YES
```

An obligation coded PARTIAL on a decisive field is coded
`PARTIAL_UNRESOLVED` for bottleneck purposes: it is reported separately,
remains in the adjudicable / currently-uncovered denominator, and
contributes to no positive bottleneck numerator. It is NOT a fifth
bottleneck class (see PARTIAL handling below).

## PARTIAL handling (frozen)

```text
YES / PARTIAL / NO are reported as separate counts.

PARTIAL:
- never contributes to a positive dominance numerator;
- remains in the adjudicable denominator;
- cannot be silently rounded to YES or NO;
- is separately reported per workload and corpus-wide.

For bottleneck coding, an obligation whose decisive field is PARTIAL is
coded PARTIAL_UNRESOLVED (denominator status only, not a bottleneck class).
```

## Calibration-only note

BEHAVIORAL-ABSTRACTION-00 W1-W4 specifications were deliberately authored as
complete frozen domain semantics. They may be used ONLY as calibration
examples for the taxonomy; they never count toward any confirmatory result.
