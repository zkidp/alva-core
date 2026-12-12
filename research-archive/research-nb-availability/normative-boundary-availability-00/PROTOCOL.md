# NORMATIVE-BOUNDARY-AVAILABILITY-00 — Protocol Draft (zero code)

```text
status : PACKET_DRAFT (not frozen; awaiting protocol-owner review)
date   : 2026-08-24
```

## Research question (candidate frozen wording)

> For semantic obligations blocked by missing normative domain boundaries,
> does the required boundary exist in the prospectively defined frozen pre-T0
> normative search universe in an authoritative or legitimately normative
> artifact but remain unsurfaced, or is no admissible normative boundary
> found in that frozen search universe?

## Scope

```text
- diagnostic discovery packet ONLY: no implementation, no compiler/checker/
  core change, no new workload acquisition;
- exploratory cases (the MISSING_DOMAIN_BOUNDARY cluster from
  SPEC-ACTIONABILITY-00):
    W2-1
    W2-2
    W3-1
- the analysis distinguishes:
    "not brought into the current issue bundle"
  from
    "no admissible normative boundary is found in the prospectively defined
     frozen pre-T0 search universe".
```

## Pre-analysis SEARCH-UNIVERSE-MANIFEST (candidate frozen)

Before any boundary classification, generate
`SEARCH-UNIVERSE-MANIFEST.md` recording, per workload:

```text
frozen base commit
all candidate normative artifact paths inspected
artifact category
SHA-256 / snapshot identity
external normative references discovered
external capture status
```

The manifest is frozen BEFORE semantic boundary analysis. This gives the
`ABSENT_IN_FROZEN_SEARCH_UNIVERSE` class an auditable artifact set: the
packet's "complete frozen search universe" is exactly the set listed in the
manifest, no more and no less.

## Boundary classification (candidate frozen)

```text
BOUNDARY_ALREADY_SURFACED
BOUNDARY_EXISTS_BUT_UNLINKED
BOUNDARY_PARTIALLY_SPECIFIED
BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE
BOUNDARY_AUTHORITY_AMBIGUOUS
UNKNOWN
```

## FROZEN_PRE_T0_NORMATIVE_SEARCH_UNIVERSE (candidate frozen, exhaustive)

```text
For each workload:

1. frozen HELDOUT-01 pre-T0 repository snapshot;
2. every documentation / API / schema / type / design artifact physically
   present in that frozen snapshot;
3. external normative artifact ONLY if a frozen pre-T0 project artifact
   explicitly references/delegates to it;
4. each such external artifact must have exact identity/version and be
   captured + hashed BEFORE semantic inspection.
```

Excluded (not part of the search universe):

```text
- current/live repository state;
- later wiki / docs / comments / PRs;
- unversioned external material;
- a standard selected only because the analyst knows it is relevant;
- private/unavailable material;
- implementation behavior promoted to norm.
```

## Boundary classification decision function (candidate frozen)

Each obligation receives EXACTLY ONE class via this mutually exclusive,
exhaustive decision order:

```text
A. complete normative boundary present and surfaced in the authoritative
   task-facing corpus available pre-T0
     -> BOUNDARY_ALREADY_SURFACED

B. complete normative boundary exists in an admissible pre-T0 artifact but
   the task/obligation does not surface or link that artifact
     -> BOUNDARY_EXISTS_BUT_UNLINKED

C. admissible normative evidence supplies some but not all components
   needed for the complete boundary
     -> BOUNDARY_PARTIALLY_SPECIFIED

D. candidate boundary content exists but whether the artifact has normative
   authority cannot be established from frozen evidence
     -> BOUNDARY_AUTHORITY_AMBIGUOUS

E. corpus/provenance/access incompleteness prevents adjudication
     -> UNKNOWN

F. otherwise (the complete frozen search universe was adjudicated and no
   admissible normative artifact supplies any sufficient boundary)
     -> BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE
```

Class definitions:

```text
BOUNDARY_ALREADY_SURFACED:
  normative boundary is present in the authoritative task-facing corpus
  available to the obligation before T0.

BOUNDARY_EXISTS_BUT_UNLINKED:
  complete normative boundary exists in an admissible pre-T0 artifact, but
  the task/obligation does not surface or link that artifact.

BOUNDARY_PARTIALLY_SPECIFIED:
  admissible normative evidence supplies some but not all components needed
  for the complete boundary.

BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE:
  the complete frozen search universe was adjudicated and no admissible
  normative artifact supplies any sufficient boundary.

BOUNDARY_AUTHORITY_AMBIGUOUS:
  candidate boundary content exists, but whether the artifact has normative
  authority cannot be established from frozen evidence.

UNKNOWN:
  corpus/provenance/access incompleteness prevents adjudication.
```

Claim-strength note: `BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE` means
ONLY "no admissible normative boundary was found in the prospectively
defined frozen pre-T0 search universe." It does NOT claim global historical
absence ("the boundary did not exist pre-T0").

## Per-case record (candidate frozen)

```text
obligation_id
blocking_boundary
boundary_class
evidence_of_boundary_in_search_universe
exact_frozen_location
authority_status
surfaced_or_not
unresolved_information
```

## Decision fork (informational; NOT an implementation decision)

```text
Independence/aggregation (frozen):
  W2-1 + W2-2 = ONE independent workload/source task (participle#192)
  W3-1        = ONE independent workload/source task (ozzo-validation#174)

Report BOTH:
  - per-obligation counts;
  - per-independent-workload pattern.

No obligation-majority gate is used as a research-direction threshold.

Interpretive signals ONLY:
  If BOUNDARY_EXISTS_BUT_UNLINKED recurs across INDEPENDENT workloads,
  that supports preparing a future surfacing/linking evidence packet.
  If BOUNDARY_ABSENT_IN_FROZEN_SEARCH_UNIVERSE recurs across INDEPENDENT
  workloads, that supports preparing a future explicit-contract-availability
  packet. It does NOT itself imply that explicit contract authoring is
  required; it only supports FURTHER RESEARCH on that direction.
```

This packet only diagnoses which fork applies; it does not authorize either
research line, and it does not authorize either direction from a 2/3
obligation majority.

## Outputs

```text
SEARCH-UNIVERSE-MANIFEST.md        (frozen BEFORE boundary classification)
W2-1-BOUNDARY-ANALYSIS.md
W2-2-BOUNDARY-ANALYSIS.md
W3-1-BOUNDARY-ANALYSIS.md
BOUNDARY-CLASSIFICATION-APPLICATION.md
INDEPENDENT-WORKLOAD-PATTERN.md
DISCOVERY-AUDIT.md
DISCOVERY-FREEZE.md
```

## Model discipline (inherited)

```text
discover / link / classify / surface  — allowed
guess / invent / silently complete    — forbidden
```

## Stop condition

```text
Stop for protocol-owner review BEFORE any boundary analysis on W2-1 /
W2-2 / W3-1.
```
