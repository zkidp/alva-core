# NORMATIVE-BOUNDARY-REPLICATION-00 — Protocol Draft (zero code)

```text
status : PACKET_DRAFT (not frozen; awaiting protocol-owner review)
date   : 2026-08-24
```

## Research question (candidate frozen wording)

> In new independent boundary-blocked workloads, which boundary class
> recurs: BOUNDARY_PARTIALLY_SPECIFIED, BOUNDARY_EXISTS_BUT_UNLINKED, or
> another class?

## Scope

```text
- replication/discrimination packet ONLY: no implementation, no
  compiler/checker/core change;
- 6 NEW independent workloads, >= 3 semantic domains, max 2 workloads per
  domain, six DISTINCT repositories;
- ONE primary boundary obligation per independent workload (P0-2 function);
- apply the FROZEN boundary taxonomy and A-F decision function, byte-pinned
  to NORMATIVE-BOUNDARY-AVAILABILITY-00 (see Byte-pin below);
- each selected workload gets a workload-specific SEARCH-UNIVERSE-MANIFEST
  frozen BEFORE A-F boundary classification (same measurement as the closed
  packet).
```

## Frozen source universe (candidate; fixed order, domain mapping)

```text
1.  mitchellh/mapstructure      configuration
2.  google/go-cmp               validation
3.  hashicorp/go-multierror     API/error semantics
4.  pquerna/otp                 security/privacy
5.  samber/lo                   data-structure/algorithm
6.  spf13/afero                 build/tooling
7.  stretchr/testify            other
8.  miekg/dns                   API/error semantics
9.  gorilla/websocket           API/error semantics
10. go-chi/chi                  API/error semantics
11. streadway/amqp              API/error semantics
12. prometheus/client_golang    other
```

No repository in this universe appeared in any prior ALVA evidence packet.
The order is frozen before enumeration.

## Phase A — prospective selection (candidate frozen, outcome-blind)

```text
Acquisition (same total-function discipline as prior packets; byte-pinned
mechanics):
  - open non-PR issues, ordered created_at DESC then issue_number DESC;
  - A = task-labeled issues first, B = remaining; frozen JUNK predicate;
  - first surviving issue per source;
  - eligibility: pre-T0 base commit (default branch; greatest commit
    timestamp < issue.created_at; tie -> lexicographically smallest full
    SHA); acceptance_test_artifact_exists (exact filename predicate); not
    excluded.

Mechanics byte-pins (exact predicates byte-identically inherited from
HELDOUT-00 WORKLOAD-SELECTION.md):

```text
source packet : semantic-evidence-ingestion-heldout-00
branch        : codex/semantic-evidence-ingestion-heldout-00
commit        : 96d5d34e2410ac2e3877424aa26e356c0cc39432
file          : semantic-evidence-ingestion-heldout-00/WORKLOAD-SELECTION.md
SHA-256       : 14BA04FF387301BCF998AD73387FCC0761C19825353F83D359767744DD8F0C95
inherited sections:
  TASK_LABEL_MATCH (exact vocabulary + A/B priority scan)
  JUNK title predicate (base regex + QUESTION_FORM + META_OR_CONTRIBUTION
    + EMPTY_TITLE; base regex also byte-pinned to
    spec-avail-00/recovery-pack/build_candidate_pool.py
    SHA-256 99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3)
  acceptance_test_artifact_exists (exact filename predicate)
  pre-T0 base commit rule
```

Base-commit timestamp field (frozen): the comparison
`commit timestamp < issue.created_at` uses the commit COMMITTER timestamp
(`commit.committer.date`), consistent with the byte-pinned mechanics. The
tie-break is lexicographically smallest full commit SHA.

Independence / exclusion:
  - exact repo+task identity never used in any prior ALVA evidence packet;
  - alecthomas/participle and go-ozzo/ozzo-validation (the
    NORMATIVE-BOUNDARY-AVAILABILITY-00 exploratory source repos) are
    excluded from this replication;
  - six selected workloads come from six DISTINCT repositories.

Domain assignment:
  - from the frozen source-repo mapping above, at Phase A, metadata only;
  - NEVER recoded after semantic inspection.

Selection:
  - deterministic exactly-six: scan in frozen source order; take the
    earliest candidate whose inclusion does not make the final >=3-domain /
    max-2-per-domain constraints impossible; stop at exactly 6.

Capture-before-selection:
  - task bytes (issue/title/body/comments) + pre-T0 repo snapshot, hashed,
    BEFORE final selection.

NO boundary-class inspection is performed during Phase A (selection is
outcome-blind).

If the pool cannot yield exactly 6 with >=3 domains and max 2/domain:
  HOLD_REPLICATION_POOL_CONSTRAINT_UNSATISFIABLE
```

## P0-2 — ONE primary boundary obligation (candidate frozen)

```text
1. Extract ALL atomic obligations from authoritative task semantics
   (title/body authoritative; comments/repo/tests supporting only), per the
   frozen extraction discipline.

2. Apply the frozen BOUNDARY_BLOCKED_GATE: an obligation is boundary-blocked
   iff its missing semantic component class is one of:
     MISSING_DOMAIN_BOUNDARY
     MISSING_API_CONTRACT
     MISSING_STATE_SPACE
     MISSING_TRIGGER
   (missing oracle or expected-outcome alone does NOT qualify).

   Gate classification uses the frozen missing-info taxonomy, byte-pinned
   from SPEC-ACTIONABILITY-00:

   ```text
   source packet : spec-actionability-00
   branch        : codex/spec-actionability-00
   commit        : 871990d79c02f3c9d899cd0f5317580eaad2459e
   file          : PROTOCOL.md
   SHA-256       : F42388F5A4C5B8845BF6BEB439C9F8B26DB53501A501E217A83DF43007574A5F
   inherited     : missing-info taxonomy (9 classes) with the MULTI-LABEL
                   rule (missing_info_classes: one or more; no forced single
                   selection)
   ```

   Multi-label qualification: an obligation QUALIFIES iff at least one of
   its frozen missing-info labels is in the four-class qualifying set. E.g.,
   `MISSING_DOMAIN_BOUNDARY + MISSING_ORACLE` still qualifies (no post-hoc
   judgment about which label "matters").

   Operational definitions of the four outcome-bearing labels (frozen):

   ```text
   MISSING_TRIGGER:
     authoritative semantics state a behavior/outcome but do not determine
     the condition/input/event under which it is required to apply.

   MISSING_DOMAIN_BOUNDARY:
     authoritative semantics state a conceptual rule but do not determine
     the complete set/boundary of domain cases to which the rule applies.

   MISSING_STATE_SPACE:
     authoritative semantics require state-dependent behavior but do not
     determine the required states and/or transitions sufficiently.

   MISSING_API_CONTRACT:
     authoritative semantics require externally observable/API-level
     behavior but do not determine the relevant operation/interface/
     precondition/postcondition contract sufficiently.
   ```

   Multi-label assignment (frozen):

   ```text
   assign every definition that independently applies;
   no forced priority among labels.

   qualifying:
     iff >= 1 DETERMINATELY assigned label is in the four-class set.
   ```

   Unresolved-label adjudication (frozen):

   ```text
   If the frozen evidence is insufficient to decide whether one of the four
   definitions applies, do not guess. Record the classification as
   unresolved. That atomic obligation does NOT qualify from that unresolved
   label alone; it qualifies only if another determinately assigned
   qualifying label holds.
   ```

3. If 0 qualifying obligations:
     NON_CODEABLE_FOR_BOUNDARY_REPLICATION

4. If >= 1 qualifying obligation: select the FIRST qualifying obligation in
   frozen authoritative order (the order obligations are recorded in the
   frozen extraction).

5. The primary obligation is frozen BEFORE the normative-search-universe
   classification begins.
```

Forbidden after semantic inspection:

```text
pick most informative / clearest / strongest / easiest to classify
```

This makes "one workload = one vote" mechanical.

## Per-workload search-universe manifest (candidate frozen)

```text
selected workload
  -> freeze normative artifact universe (pre-T0 repo snapshot docs/API/
     schema/type/design artifacts; external only if explicitly referenced
     and captured+hashed before semantic use)
  -> SEARCH-UNIVERSE-MANIFEST (frozen)
  -> THEN apply A-F boundary classification
```

## Packet outcome (candidate frozen; mutually exclusive, exhaustive)

```text
Definitions (frozen):
  qualifying workload:
    a primary boundary obligation was successfully frozen
    (workload is NOT NON_CODEABLE_FOR_BOUNDARY_REPLICATION).

  classifiable workload:
    a qualifying workload whose A-F result is NOT UNKNOWN.

  UNKNOWN:
    reported in the six-workload denominator, but does NOT count toward the
    >=4 classifiable-workload minimum, and never yields a replication
    result.

  AUTHORITY_AMBIGUOUS:
    a valid A-F classification; counts as classifiable.

  NON_CODEABLE_FOR_BOUNDARY_REPLICATION:
    not a qualifying workload and not classifiable.

If classifiable workloads < 4:
  INSUFFICIENT_BOUNDARY_REPLICATION_EVIDENCE

Else evaluate class replication over ALL SIX selected workloads:
  BOUNDARY_EXISTS_BUT_UNLINKED >= 4/6:
  SURFACING_PATTERN_REPLICATED
  -> preparation of a surfacing/linking packet is supported

  BOUNDARY_PARTIALLY_SPECIFIED >= 4/6:
  PARTIAL_SPECIFICATION_PATTERN_REPLICATED
  -> preparation of a boundary-completion/elicitation packet is supported

  any other single frozen boundary class >= 4/6:
  OTHER_BOUNDARY_CLASS_REPLICATED(<class>)
  -> no capability direction authorized

  else:
  MIXED_NO_REPLICATED_BOUNDARY_PATTERN
  -> no unified upstream capability supported
```

Consequences:

```text
- 4x UNKNOWN -> classifiable < 4 -> INSUFFICIENT (no "UNKNOWN replicated"
  conclusion);
- 4x AUTHORITY_AMBIGUOUS -> classifiable >= 4 ->
  OTHER_BOUNDARY_CLASS_REPLICATED(AUTHORITY_AMBIGUOUS);
- NON_CODEABLE workloads never count as classifiable.
```

This makes the RQ's "or another class?" answerable with exactly one
interpretation.

## Byte-pin (inherited taxonomy)

```text
The six boundary classes, their definitions, and the A-F decision function
are inherited byte-identically from NORMATIVE-BOUNDARY-AVAILABILITY-00:

branch : codex/normative-boundary-availability-00
commit : 65c1c90d7b9480b61e650073da9c1c4f72bbd6cf
file   : PROTOCOL.md
SHA-256: DE8CF4C7D90D89B31129F137775280AF5E6D98E69251385624205DDE8E20A8CC
```

## Non-goals

```text
- no SEMANTIC-EVIDENCE-SURFACING-00 opening in this packet;
- no EXPLICIT-CONTRACT-ELICITATION-00 opening in this packet;
- no HELDOUT-02;
- no LLM inference => missing contract.
```

## Model discipline (inherited)

```text
discover / link / classify / surface  — allowed
guess / invent / silently complete    — forbidden
```

## Stop condition

```text
Stop for protocol-owner review BEFORE source-universe enumeration.
```
