# SPEC-AVAIL-00 — Diagnostic Classification Gate (frozen)

> Diagnostic outcomes only. This gate authorizes NO language/compiler
> feature, regardless of outcome.

## Denominator definitions

```text
adjudicable obligation:
  an extracted atomic obligation with source status SOURCE_CONSISTENT and
  sufficient provenance to code the frozen taxonomy.

SOURCE_CONFLICT and SOURCE_AMBIGUOUS obligations are NON-ADJUDICABLE for
dominance calculations:
  - they remain in provenance and are reported separately;
  - they contribute to NEITHER dominance numerators NOR adjudicable
    denominators.

currently-uncovered obligation:
  an adjudicable obligation for which
    current_checker_relation_support != YES
    OR checking_system_visible_pre_T0 != YES
    OR machine_actionable_pre_T0 != YES.
```

Rules:

```text
- SOURCE_CONFLICT / SOURCE_AMBIGUOUS obligations are non-adjudicable (see
  definition above).
- PARTIAL never contributes to a positive dominance numerator and remains in
  the adjudicable denominator.
- Obligations with PARTIAL on a decisive field are coded PARTIAL_UNRESOLVED:
  they remain in the adjudicable / currently-uncovered denominator and
  contribute to no positive bottleneck numerator.
- Per-workload diagnosis is based on currently-uncovered adjudicable
  obligations, not on an undefined "non-checkable" set.
```

## Per-workload diagnosis

Code every adjudicable currently-uncovered obligation with its bottleneck
class (CODING-TAXONOMY.md), then classify the workload by its dominant class:

```text
For every adjudicable currently-uncovered obligation:
- assign AVAILABILITY_BLOCKED / INGESTION_BLOCKED /
  CHECKING_CAPABILITY_BLOCKED when the frozen exact conditions are met;
- obligations with PARTIAL on a decisive field are coded PARTIAL_UNRESOLVED,
  remain in the workload denominator, and contribute to no positive
  bottleneck numerator.

AVAILABILITY_DOMINANT:
  count(AVAILABILITY_BLOCKED) > 0.5 * count(currently-uncovered
  adjudicable obligations)

INGESTION_DOMINANT:
  count(INGESTION_BLOCKED) > 0.5 * count(currently-uncovered adjudicable
  obligations)

CHECKING_DOMINANT:
  count(CHECKING_CAPABILITY_BLOCKED) > 0.5 * count(currently-uncovered
  adjudicable obligations)

CURRENTLY_SUPPORTED_WORKLOAD:
  zero currently-uncovered adjudicable obligations.
  It is codeable but contributes to no bottleneck-dominant workload count.

MIXED:
  no single bottleneck class dominates
```

## Packet-level outcomes (predeclared thresholds)

Semantic obligation is the measurement unit; workload is the replication
unit. Pooled obligation counts alone never determine a packet-level outcome.

```text
SPECIFICATION_AVAILABILITY_DOMINANT:
  >= 4 of 6 workloads AVAILABILITY_DOMINANT across >= 3 distinct domains.

SPECIFICATION_INGESTION_DOMINANT:
  >= 4 of 6 workloads INGESTION_DOMINANT across >= 3 distinct domains.

CHECKING_CAPABILITY_DOMINANT:
  >= 4 of 6 workloads CHECKING_DOMINANT across >= 3 distinct domains.

MIXED:
  no replicated single bottleneck meets a dominant threshold AND >= 4 of 6
  workloads are codeable. This may include CURRENTLY_SUPPORTED_WORKLOAD
  cases.

INSUFFICIENT_EVIDENCE:
  < 4 of 6 workloads codeable, or extraction cannot be frozen per protocol.
```

## Consequence rule

```text
SPECIFICATION_AVAILABILITY_DOMINANT -> future packet: specification
  representation (separate evidence cycle).
SPECIFICATION_INGESTION_DOMINANT -> future packet: ingestion / interface
  exposure (separate evidence cycle).
CHECKING_CAPABILITY_DOMINANT -> future packet: checker capability (separate
  evidence cycle).
Neither outcome authorizes a change in this packet.
```

## Decision discipline

- Thresholds are frozen before workload selection.
- A result must replicate across multiple independent workloads before being
  called "dominant."
- Paper-2 / SPEC-WEIGHT / BEHAVIORAL-ABSTRACTION observations are discovery
  context only; they never count toward these thresholds.
