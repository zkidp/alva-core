# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Protocol Draft (zero code)

```text
status : PACKET_DRAFT (not frozen; awaiting protocol-owner review)
date   : 2026-08-24
```

## Research question (candidate frozen wording)

> In the prospectively frozen, domain-balanced workload sample produced by
> this protocol, what fraction of selected workloads fall into funnel
> classes A/B/C/D, especially C = BOUNDARY_BLOCKED_QUALIFYING?

## Primary estimand and claim strength (candidate frozen)

```text
Primary estimand:
  In the prospectively frozen, domain-balanced workload sample produced by
  this protocol, the fraction of selected workloads in funnel classes
  A/B/C/D, especially C = BOUNDARY_BLOCKED_QUALIFYING.

Claim strength:
  sample-relative descriptive eligibility rate ONLY.
  NO population prevalence claim over software tasks in general.
```

This is a descriptive, domain-balanced **applicability cross-section**, not
a probability-sample prevalence estimate.

## Sample (candidate frozen)

```text
selected workload n      = 18
frozen semantic domains  = 9
selected per domain      = exactly 2
distinct repositories    = 18
max 1 workload/repository

source universe          = 27 NEW repositories
                           9 domains x 3 source repositories/domain
                           fixed within-domain source order
                           (list below; none in any prior ALVA evidence
                           packet or prior frozen source universe)
```

## Frozen source universe (candidate; 27 repos, 3 per domain, fixed order)

```text
serialization/parsing:  tidwall/pretty, mailru/easyjson, json-iterator/go
validation:             xeipuuv/gojsonschema, santhosh-tekuri/jsonschema,
                        ajv-validator/ajv
security/privacy:       square/go-jose, caddyserver/certmagic, golang/oauth2
date-time:              araddon/dateparse, adhocore/gronx, mileusna/ical
data-structure/algorithm: workiva/go-datastructures, smallnest/queue,
                        zoumo/goset
build/tooling:          goreleaser/goreleaser, google/wire, mgechev/revive
configuration:          alexflint/go-arg, kelseyhightower/envconfig,
                        ilyakaznacheev/cleanenv
API/error semantics:    valyala/fasthttp, go-kit/kit, labstack/echo
other:                  uber-go/zap, golang/groupcache, etcd-io/bbolt
```

## Phase A — domain-quota selection (candidate frozen, outcome-blind)

```text
Acquisition per source (TOTAL FUNCTION, byte-pinned mechanics):
  open non-PR issues ordered created_at DESC then issue_number DESC;
  A = task-labeled first, B = remaining; frozen JUNK predicate;
  first surviving issue per source; pre-T0 base commit (default branch,
  COMMITTER timestamp < created_at, lex-smallest SHA tie);
  acceptance_test_artifact_exists; exclusions.

Per domain, mechanically take the FIRST 2 eligible source candidates in the
fixed within-domain source order (one workload per repository).

If any domain yields fewer than 2 eligible workloads:
  HOLD_ELIGIBILITY_DOMAIN_QUOTA_UNSATISFIABLE

Final sample is always: 18 workloads, 18 distinct repositories, 9 domains,
exactly 2/domain.

NO boundary-class inspection during selection (outcome-blind).
Capture-before-selection for all eligible candidates.
```

## Funnel classification A/B/C/D (candidate frozen; total function)

```text
Step 1
Extract all candidate atomic obligations from authoritative task semantics
(title/body authoritative; comments/repo/tests supporting only).

Step 2
If it cannot be determined whether any valid semantic obligation exists
without guessing:
    D = UNRESOLVED

Step 3
If zero valid obligations exist and there is no unresolved candidate:
    A = NO_VALID_SEMANTIC_OBLIGATION

Step 4
For every valid obligation, apply BOUNDARY_BLOCKED_GATE.

If >= 1 obligation is determinately qualifying:
    C = BOUNDARY_BLOCKED_QUALIFYING
    (C wins even if another obligation is unresolved)

Else if >= 1 valid obligation exists AND every potentially outcome-changing
gate judgment is determinate AND none qualifies:
    B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED

Else:
    D = UNRESOLVED
```

```text
C has precedence once existence is established.
B requires a complete negative gate result.
D absorbs unresolved cases that could change A/B/C.
Every workload receives EXACTLY ONE class.
```

## VALID_SEMANTIC_OBLIGATION / extraction validity block (candidate frozen)

```text
1. Descriptive current behavior / observation alone does NOT imply a
   required inverse or replacement behavior.

2. A question, request for help, or implementation inquiry does NOT by
   itself create a correctness-relevant semantic obligation.

3. Alternative remedies expressed as A OR B are NOT independent required
   obligations unless the authoritative text separately requires each.

4. Conditional/provisional modality must be preserved
   (IF v2..., could..., alternatively..., etc.).

5. Missing implementation detail, exposure mechanism, or unspecified edge
   cases do NOT by themselves establish MISSING_API_CONTRACT.

6. An obligation is valid only when authoritative title/body asserts a
   correctness-relevant required/proposed semantic proposition sufficiently
   to preserve its actual modality without inventing an outcome.
```

These rules incorporate the accepted semantic-extraction corrections from
the closed replication packet:

```text
semantic-extraction corrections:
  NORMATIVE-BOUNDARY-REPLICATION-00
  phase-b/PHASE-B-SEMANTIC-EXTRACTION-ERRATUM.md
  commit 2b1e800874ddfe541158ae62cb452dea83644b98
  SHA-256 820204E2DEB195AD21F1BEE7AA0103B74FB4D0C4A366E4B2DFDBE0B2E7992064
```

`A = NO_VALID_SEMANTIC_OBLIGATION` is a measurement result, not mere
preprocessing: extraction validity directly shapes A/B/C/D.

## Statistical output (candidate frozen)

```text
Descriptive only:
  A/18, B/18, C/18, D/18 (counts and fractions)
  per-domain counts (0/2, 1/2, 2/2 per class)

NO inferential population prevalence interval (the source frame is not a
probability sample; a binomial CI would overstate precision).
```

## Packet terminal (candidate frozen; result-independent)

```text
If any domain yields fewer than 2 eligible sources:
  HOLD_ELIGIBILITY_DOMAIN_QUOTA_UNSATISFIABLE

Else if exactly 18 workloads are frozen and every workload receives exactly
one A/B/C/D classification:
  ELIGIBILITY_CROSS_SECTION_MEASURED

Else:
  HOLD_ELIGIBILITY_MEASUREMENT_INCOMPLETE
```

Closure freezes only:

```text
A = x/18
B = y/18
C = z/18
D = w/18
x+y+z+w = 18

plus per-domain descriptive counts
```

The packet MUST NOT produce in-packet claims such as:

```text
C is rare
C is common
A dominates
B dominates
eligibility is low/high in software tasks generally
```

Those are future-packet motivation only, not adjudicated outcomes of this
packet. No in-packet threshold for rare/common/substantial/dominant exists.

## Inherited provenance (candidate frozen; triple byte-pin)

```text
Phase-A acquisition mechanics:
  SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00
  commit 96d5d34e2410ac2e3877424aa26e356c0cc39432
  file   semantic-evidence-ingestion-heldout-00/WORKLOAD-SELECTION.md
  SHA-256 14BA04FF387301BCF998AD73387FCC0761C19825353F83D359767744DD8F0C95

Inherited ONLY:
  - TASK_LABEL_MATCH + A/B priority scan
  - JUNK predicate
  - acceptance_test_artifact_exists filename predicate
  - pre-T0 base-commit mechanics
  - provenance-preservability / capture discipline

This packet DOES NOT inherit:
  - HELDOUT-00 source universe
  - 8-10 pool bound
  - HELDOUT-00 exactly-6 selection function

Those are replaced by this packet's frozen 27-source / 9-domain /
exactly-2-per-domain design.

Base-commit timestamp comparison in this packet uses:
  commit.committer.date

Taxonomy names + multi-label basis:
  SPEC-ACTIONABILITY-00
  commit 871990d79c02f3c9d899cd0f5317580eaad2459e
  file   PROTOCOL.md
  SHA-256 F42388F5A4C5B8845BF6BEB439C9F8B26DB53501A501E217A83DF43007574A5F

Operational four-label definitions + BOUNDARY_BLOCKED_GATE + unresolved
adjudication + authoritative title/body extraction discipline:
  NORMATIVE-BOUNDARY-REPLICATION-00 (frozen PROTOCOL.md)
  commit 30cee89507f31f62b9a7888ad53fe5ddfe775ffe
  SHA-256 04FD84BBE1A1AF81A9A0B15935B86DD00E9DDD3F3849E14443BE3529A0894561
```

## Strict funnel boundary

```text
title/body
  -> valid atomic obligation?
  -> frozen missing-info gate
  -> A/B/C/D

comments/repo/tests remain supporting-only and NEVER complete the task
semantic boundary.

SEARCH-UNIVERSE-MANIFEST is NOT part of this packet: the measurement is
task-facing eligibility (as in the closed replication packet's Phase B),
NOT repository-wide normative completeness. No A-F classification, no
repo-wide completion, no boundary-mechanism analysis.
```

## Informational decision fork (candidate frozen; P1 revised)

```text
A substantial:
  task-to-obligation / task-to-contract transition deserves study.

B substantial:
  boundary-gap research has limited applicability; NO elicitation rationale
  follows from B itself (B means the semantics are already sufficiently
  determined).

C substantial:
  future mechanism replication (surfacing vs partial-specification) may be
  worthwhile.

D substantial:
  evidence/authority resolution deserves study.

None of these opens a capability packet automatically.
```

## Non-goals

```text
- no capability packet;
- no surfacing/partial-specification discrimination;
- no A-F boundary classification;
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
