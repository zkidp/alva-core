# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Workload Selection (Phase A)

> Phase A is redesigned relative to HELDOUT-00: the eligible pool has NO
> upper bound. All acquisition rules remain a TOTAL FUNCTION.

## Frozen domain vocabulary (unchanged)

```text
serialization/parsing
validation
security/privacy
date-time
data-structure/algorithm
build/tooling
API/error semantics
configuration
other
```

Domain assignment is frozen at Phase-A selection from the source-repository
mapping below and is NEVER recoded after semantic inspection.

## Frozen source universe (fixed order; NEW, none in any prior packet)

```text
1.  tidwall/gjson             serialization/parsing
2.  alecthomas/participle     serialization/parsing
3.  go-ozzo/ozzo-validation   validation
4.  gookit/validate           validation
5.  sethvargo/go-password     security/privacy
6.  golang-module/carbon      date-time
7.  gammazero/deque           data-structure/algorithm
8.  golangci/golangci-lint    build/tooling
9.  knadh/koanf               configuration
10. spf13/pflag               configuration
11. gin-gonic/gin             API/error semantics
12. rs/zerolog                other
```

No source repository in this universe appeared in HELDOUT-00, SPEC-AVAIL-00,
or any prior ALVA evidence packet. The order is frozen before enumeration.

## Mechanical per-source acquisition (TOTAL FUNCTION; unchanged discipline)

```text
1. list open non-PR issues, ordered created_at DESC, then issue_number DESC;
2. partition into A (TASK_LABEL_MATCH) and B (remaining);
3. scan A first, then B; apply the frozen JUNK predicate;
4. take the FIRST issue surviving all frozen screens;
5. eligibility:
     - pre-T0 base commit (default branch; greatest commit timestamp <
       issue.created_at; tie -> lexicographically smallest full SHA);
     - acceptance_test_artifact_exists = YES (exact filename predicate);
     - NOT excluded (frozen exclusion list below);
     - provenance preservable.
```

### TASK_LABEL_MATCH (frozen exact; reproduced verbatim)

```text
normalize(issue label) = label.lower().strip()

TASK_LABEL_MATCH iff normalized labels of the issue intersect:
  bug | enhancement | feature | feature request
  | type: bug | type: enhancement | kind/bug | kind/feature

Priority/fallback:
  A = open non-PR issues with TASK_LABEL_MATCH, ordered created_at DESC,
      then issue_number DESC
  B = all remaining open non-PR issues, ordered created_at DESC, then
      issue_number DESC
  scan A first; if NO A issue survives all frozen screens, scan B;
  take the first surviving issue.
```

### JUNK title predicate (frozen exact; reproduced verbatim)

```text
JUNK iff the title matches ANY of the following.

Base regex (verbatim; byte-pinned to
spec-avail-00/recovery-pack/build_candidate_pool.py,
SHA-256 99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3):
  (\?\s*$)
  |^\s*(cut|publish|release|bump|homebrew|update|merge|backport|rebase)\b
  |registered successfully|revive|please|thanks|thank you|hello|welcome|spam|
  build\(deps\)|dependabot|meta ai|app store|android|ios|windows phone|
  issue #\d+ created|auto-generated|automated|created by github|saddle lake|
  ^\s*(how|why|when|which|what|can i|is it|does it|any plan|roadmap)\b

normalize_title(t) = t.lower().strip()

QUESTION_FORM:
  normalize_title contains "?" OR starts with ANY of:
  how | why | when | which | what | can | could | is | are | do | does |
  should | would | may | might | any plan | roadmap | possible

META_OR_CONTRIBUTION:
  normalize_title contains ANY of:
  please | thanks | thank you | hello | welcome | spam | any update |
  status | eta | roadmap | any plan

EMPTY_TITLE:
  normalize_title == ""
```

### acceptance_test_artifact_exists (frozen exact; reproduced verbatim)

```text
YES iff the frozen base tree contains at least one path matching ANY of:
  test/** | tests/** | spec/** | fixtures/** | testdata/**
  | *_test.* | *_spec.* | *.test.*

Filename inventory only; contents are never inspected during Phase A.
```

### pre-T0 base commit (frozen exact; reproduced verbatim)

```text
search branch: repository default branch

base commit: the commit reachable on the default branch with commit
  timestamp < issue.created_at having the GREATEST commit timestamp;

timestamp tie: lexicographically smallest full commit SHA.
```

Byte-pinned to HELDOUT-00 final WORKLOAD-SELECTION.md:

```text
SHA-256: 14BA04FF387301BCF998AD73387FCC0761C19825353F83D359767744DD8F0C95
commit  : 96d5d34e2410ac2e3877424aa26e356c0cc39432
inherited sections: TASK_LABEL_MATCH, JUNK predicate, acceptance filename
  predicate, pre-T0 base commit rule (reproduced verbatim above).
```

## Exclusions (frozen)

```text
- HELDOUT-00 exact candidate tasks (identities exposed in a failed
  acquisition cycle; sealed as secondary/exploratory only):
    goccy/go-json#436            PuerkitoBio/goquery#198
    asaskevich/govalidator#386   google/uuid#221
    golang-jwt/jwt#508           robfig/cron#159
    emirpasic/gods#293           golang-migrate/migrate#626
    spf13/viper#2095             spf13/cobra#2154
    go-resty/resty#1195          sirupsen/logrus#408
- SPEC-AVAIL-00 C01-C11 v2 tasks and v1-only identities;
- W3-1 / W3-2 / W4-1 and their exact source tasks (discovery-only);
- any exact workload previously inspected in ANY ALVA evidence packet;
```

## Phase-A independence criterion (operational, mechanical)

```text
A candidate is independent for Phase-A selection iff:
- its exact repository + task/issue identity has never appeared in a prior
  ALVA evidence packet; AND
- its source repository is not part of any frozen excluded source set.

NO semantic mutation/variant/renaming judgment is performed in Phase A.
```

## POST-UNSEAL INDEPENDENCE AUDIT (predeclared; after Phase B, before C1/C2)

```text
If authoritative semantics show that a selected workload is a direct
renaming/copy/mutation of a task already used in a prior ALVA evidence
packet:
  independence_status = NON_INDEPENDENT
  workload = NON-CODEABLE_FOR_CONFIRMATION
  no replacement workload is selected.

Otherwise:
  independence_status = INDEPENDENT.

This audit may not change Phase-A selection and may not trigger
replacement.
```

## Pool rule (redesigned — NO upper bound)

```text
ALL eligible candidates are retained.
No upper bound on the eligible pool size.
```

## Selection

```text
if eligible candidates < 6:
    HOLD_INSUFFICIENT_HELD_OUT_POOL

if the pool cannot yield exactly 6 while satisfying:
    >=3 domains
    max 2 workloads/domain
then:
    HOLD_DOMAIN_CONSTRAINT_UNSATISFIABLE

otherwise, select exactly 6 by the frozen deterministic selection function:
    1. retain only eligible candidates;
    2. order by the FIXED source-enumeration order;
    3. scan in that order and take the earliest candidate whose inclusion
       does not make the final >=3-domain / max-2-per-domain constraints
       impossible;
    4. continue until exactly 6.

No discretionary tie-break after enumeration.
```

## Capture-before-selection

```text
All eligible candidates are byte-captured (issue/task-brief snapshot +
full comment thread + repo snapshot at the pre-T0 base commit) and hashed
BEFORE final selection.
```

## Selection-visible metadata (allowed)

```text
task identity
repository/project identity
broad domain
artifact types available
capture timestamp
base commit availability
acceptance/test artifact existence (YES/NO only)
approximate scope
provenance preservability
```

## Forbidden selection criteria

```text
semantic obligation content
machine-actionability
whether EvidenceRecord can represent it
expected adapter
expected relation_handle
whether it will PASS
checker capability
desired outcome
```

## TOTAL FUNCTION statement

```text
candidate acquisition is a TOTAL FUNCTION of:
- frozen source order;
- issue metadata;
- frozen label matcher;
- frozen JUNK predicate;
- frozen filename inventory predicate;
- frozen base-commit rule;
- frozen exclusion/provenance rules.

Given the same frozen repository state and issue metadata, each source
yields EXACTLY ONE candidate identity or NO_CANDIDATE.
No human tie-break or semantic judgment is permitted after candidate
enumeration begins.
```
