# SPEC-ACTIONABILITY-00 — Protocol Draft (diagnostic discovery; no code)

```text
status : PACKET_DRAFT (not frozen; awaiting protocol-owner review)
date   : 2026-08-24
```

## Research question (candidate frozen wording)

> For semantic obligations that are prospectively available but only
> `machine_actionable = PARTIAL`, what information is missing, where could
> that information come from, and can it be supplied without human semantic
> inference or domain-specific ALVA-core semantics?

## Scope

```text
- diagnostic discovery packet ONLY: no production implementation, no
  compiler/checker/core change, no new workload acquisition;
- exploratory discovery material (NOT confirmatory):
    W2-1, W2-2, W3-1, W5-1, W6-1
  (the five PARTIAL obligations from HELDOUT-01, phase-b records);
- outputs: per-obligation missing-information records, a pre-T0 evidence
  availability mapping, and completion/binding hypotheses WITHOUT inventing
  semantics.
```

## Missing-information taxonomy (candidate frozen)

```text
MISSING_TRIGGER
MISSING_DOMAIN_BOUNDARY
MISSING_STATE_SPACE
MISSING_API_CONTRACT
MISSING_EXPECTED_OUTCOME
MISSING_ORACLE
MISSING_BINDING
MISSING_CROSS_ARTIFACT_LINK
OTHER
```

The taxonomy is MULTI-LABEL:

```text
missing_info_classes: one or more classes (no forced single selection)
```

## Discovery evidence universe (frozen candidate)

```text
DISCOVERY_EVIDENCE_UNIVERSE

Primary frozen corpus:
  - HELDOUT-01 captured issue title/body
  - captured comments
  - frozen pre-T0 repository snapshot
  - frozen task identity / metadata

External normative evidence:
  allowed ONLY when:
  - explicitly referenced by the pre-T0 frozen corpus; AND
  - the referenced version existed pre-T0; AND
  - its bytes/version/identity are captured and hashed before semantic use.

Forbidden:
  - live current repository state
  - post-T0 commits/tests/comments
  - later issue resolution/fix PR
  - arbitrary web search for a missing rule
  - later documentation
```

If a standard/RFC is NOT linked in the pre-T0 corpus but a human "knows" it
should be consulted, it may NOT be counted as pre-T0 available. It is
recorded as:

```text
potential_source = STANDARD_RFC
availability_status = NOT_ESTABLISHED
note                = not established from frozen evidence
```

## Semantic role authority (frozen candidate)

Every candidate evidence source carries a semantic role:

```text
semantic_role:
  AUTHORITATIVE
  REFERENCED_NORMATIVE
  EXECUTABLE_WITNESS
  SUPPORTING_ONLY
```

Authority rules (frozen candidate):

```text
AUTHORITATIVE:
  may supply normative rule / boundary / trigger / outcome.

REFERENCED_NORMATIVE:
  may supply normative semantic content ONLY when the frozen pre-T0
  authoritative corpus explicitly delegates/references that source AND the
  exact referenced version is frozen.

EXECUTABLE_WITNESS:
  may supply a concrete instance, trigger, example, or executable oracle
  for an ALREADY authoritative semantic proposition.
  It may NOT invent or generalize a missing normative rule/boundary.

SUPPORTING_ONLY:
  may corroborate, locate, link, or explain evidence.
  It may NOT complete missing normative semantics and may never override
  authoritative evidence.
```

Defaults:

```text
EXISTING_TEST / REFERENCE_IMPLEMENTATION / repo behavior
  = EXECUTABLE_WITNESS or SUPPORTING_ONLY

unless the frozen authoritative corpus explicitly designates them as a
contract/normative source, in which case they may be REFERENCED_NORMATIVE.
```

This distinguishes "missing evidence exists somewhere" from "normatively
sufficient evidence already existed pre-T0".

## Per-obligation question (pre-T0 availability)

For every discovery obligation, ask:

```text
Could the missing information have been obtained pre-T0 from:

AUTHORITATIVE_TEXT
STRUCTURED_CONFIG
SCHEMA / TYPE INFORMATION
EXISTING_TEST
EXECUTABLE_EXAMPLE
REFERENCE_IMPLEMENTATION
STANDARD / RFC
REPO_METADATA
HUMAN_DOMAIN_KNOWLEDGE_ONLY
UNKNOWN
```

For each candidate source, record its actual availability status:

```text
source availability status:
  PRE_T0_PRESENT
  PRE_T0_PARTIAL
  PRE_T0_ABSENT
  NOT_ESTABLISHED
  NOT_APPLICABLE
```

`PRE_T0_PRESENT` means the source actually exists in the frozen pre-T0
universe; it is NOT used to mean "a test could theoretically solve this".

This mapping INFORMS whether a subsequent evidence-completion/binding
capability is warranted; it does not presuppose the answer.

## completion_status (frozen candidate)

```text
completion_status:
  COMPLETE_FROM_EXISTING_EVIDENCE
  PARTIAL_AFTER_BINDING
  NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE
  UNKNOWN

COMPLETE_FROM_EXISTING_EVIDENCE iff:

1. every missing semantic component identified for the obligation has an
   explicit pre-T0 evidence source;

2. those sources jointly determine the COMPLETE checking predicate /
   relation / oracle;

3. no human must invent:
   - a rule,
   - boundary,
   - trigger condition,
   - expected outcome,
   - state transition,
   - domain interpretation;

4. completion consists only of deterministic extraction, binding,
   normalization, or composition of already-present evidence;

5. after completion, the obligation would satisfy the SAME frozen
   machine_actionable = YES definition used in HELDOUT-01 C1.

6. every normative missing component is supplied by a semantically
   admissible source under the frozen semantic-role authority rules above
   (AUTHORITATIVE or valid REFERENCED_NORMATIVE for normative semantics;
   EXECUTABLE_WITNESS may only instantiate already-authoritative
   propositions; SUPPORTING_ONLY never completes normative semantics).
```

If any piece still requires a human to supply it:

```text
PARTIAL_AFTER_BINDING
```

An obligation is NOT COMPLETE merely because completion "looks easy".

## completion_status decision rule (frozen candidate)

```text
completion_status decision rule:

1. COMPLETE_FROM_EXISTING_EVIDENCE
   iff COMPLETE criteria 1-6 all hold.

2. PARTIAL_AFTER_BINDING
   iff at least one identified missing semantic component can be
   deterministically supplied from semantically admissible frozen pre-T0
   evidence, but one or more required components remain unsupplied or still
   require human semantic inference.

3. NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE
   iff the allowed frozen evidence universe has been adjudicated for the
   identified missing components and no admissible combination can supply
   the complete predicate/relation/oracle without human semantic inference.
   Evidence that is merely hypothetical or NOT_ESTABLISHED does not count
   as available completion evidence.

4. UNKNOWN
   iff the status cannot be adjudicated from the frozen corpus because of
   an unresolved corpus/provenance/access problem or because the missing
   component itself cannot be determined without violating the model
   discipline.
```

Decision order (mutually exclusive and exhaustive; every obligation
receives exactly ONE completion_status):

```text
A. If COMPLETE criteria 1-6 hold:
     COMPLETE_FROM_EXISTING_EVIDENCE

B. Else if the frozen record is insufficient to adjudicate completion
   without violating model discipline:
     UNKNOWN

C. Else if at least one missing component is deterministically supplied by
   admissible frozen evidence, but the complete rule is still not supplied:
     PARTIAL_AFTER_BINDING

D. Else:
     NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE
```

The decision order places UNKNOWN before PARTIAL/NOT_COMPLETABLE so that an
un-adjudicable record is never misclassified as C or D.

## Per-obligation discovery record (frozen candidate)

```text
obligation_id

frozen_partial_reason

missing_info_classes            (one or more)
missing_info_statement

candidate_source_classes

for each candidate source:
  source_class
  semantic_role
    (AUTHORITATIVE | REFERENCED_NORMATIVE | EXECUTABLE_WITNESS |
     SUPPORTING_ONLY)
  availability_status           (PRE_T0_PRESENT / PRE_T0_PARTIAL /
                                 PRE_T0_ABSENT / NOT_ESTABLISHED /
                                 NOT_APPLICABLE)
  exact_frozen_location
  pre_T0_status
  semantic_component_supplied
  requires_human_inference: YES/NO

completion_operations:
  ordered list, zero or more of
  DISCOVER | LINK | NORMALIZE | COMPOSE
  (NONE iff the list is empty)

completion_status:
  COMPLETE_FROM_EXISTING_EVIDENCE
  | PARTIAL_AFTER_BINDING
  | NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE
  | UNKNOWN

would_be_machine_actionable_after_completion:
  YES | PARTIAL | NO
  (mechanically the SAME frozen definition as HELDOUT-01 C1; this packet
   does not create a looser definition)

unresolved_information
```

## Aggregate output (no presupposition)

```text
5 exploratory PARTIAL obligations:

A = COMPLETE_FROM_EXISTING_EVIDENCE
B = PARTIAL_AFTER_BINDING
C = NOT_COMPLETABLE_FROM_FROZEN_EVIDENCE
D = UNKNOWN

The pattern (e.g., A/B/C/D counts and the dominant missing step) is reported
as the discovery result. The packet does NOT decide that evidence
completion/binding should be implemented; it evaluates whether the evidence
supports that direction.
```

## Model discipline (frozen candidate)

```text
A model may:
  discover candidate evidence
  link evidence
  classify evidence
  surface unresolved information

A model may NOT:
  guess a missing rule
  invent expected behavior
  silently complete domain semantics
```

## Non-goals

```text
- no generic EvidenceRecord / ingestion implementation;
- no checker capability expansion;
- no new ALVA core semantics;
- no HELDOUT-02 acquisition in this packet;
- no LLM-based automatic specification inference.
```

## Future gate (candidate, informational)

```text
HELDOUT-02 is a future VERIFICATION tool, not the current main line. A new
held-out confirmatory cycle is warranted only when NEW independent
workloads show machine_actionable = YES on >= 4/6 workloads (potentially
via evidence completion sources), i.e., when the confirmatory sample
problem is resolved upstream.
```

## Outputs

```text
discovery/
  W2-1-ANALYSIS.md
  W2-2-ANALYSIS.md
  W3-1-ANALYSIS.md
  W5-1-ANALYSIS.md
  W6-1-ANALYSIS.md
  MISSING-INFO-TAXONOMY-APPLICATION.md
  PRE-T0-AVAILABILITY-MAP.md
  DISCOVERY-AUDIT.md
  DISCOVERY-FREEZE.md
```

## Stop condition

```text
Stop for protocol-owner review BEFORE any discovery analysis on the five
PARTIAL obligations.
```
