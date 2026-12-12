# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Workload Selection (Phase A)

> Selection rules are frozen BEFORE any workload is chosen. Semantic bodies
> are never opened during selection.

## Frozen domain vocabulary (assigned BEFORE candidate enumeration)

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

Each candidate's domain is assigned from the FROZEN source-repository domain
mapping below (Phase-A metadata only, no title/body semantics). Domain
assignment is frozen at Phase-A selection and is NEVER recoded after
semantic inspection.

## Frozen source enumeration (fixed order, 12 sources)

```text
1.  goccy/go-json            serialization/parsing
2.  PuerkitoBio/goquery      serialization/parsing
3.  asaskevich/govalidator    validation
4.  google/uuid               validation
5.  golang-jwt/jwt            security/privacy
6.  robfig/cron               date-time
7.  emirpasic/gods            data-structure/algorithm
8.  golang-migrate/migrate    build/tooling
9.  spf13/viper               configuration
10. spf13/cobra               build/tooling
11. go-resty/resty            API/error semantics
12. sirupsen/logrus           other
```

No source repository in this enumeration appeared in SPEC-AVAIL-00 or in
any prior ALVA evidence packet. The order is frozen before any candidate
identity is enumerated.

## Mechanical per-source candidate acquisition

For each source in the fixed order:

```text
1. list open non-PR issues, ordered created_at DESC, then issue_number DESC;
2. partition into A (TASK_LABEL_MATCH) and B (all remaining) — exact
   matcher below;
3. scan A first, then B; apply the frozen JUNK predicate to each title;
4. take the FIRST issue that survives all frozen screens;
5. eligibility requires:
     - pre-T0 base commit exists (last commit strictly before issue
       creation);
     - acceptance_test_artifact_exists = YES (exact filename predicate
       below; filename inventory only);
     - NOT excluded by the frozen exclusion rules (below);
     - provenance preservable (byte capture possible).
```

### TASK_LABEL_MATCH (frozen exact matcher)

```text
normalize(issue label) = label.lower().strip()

TASK_LABEL_MATCH iff normalized labels of the issue intersect:
  bug
  enhancement
  feature
  feature request
  type: bug
  type: enhancement
  kind/bug
  kind/feature

Priority/fallback (frozen):
  A = open non-PR issues with TASK_LABEL_MATCH, ordered created_at DESC,
      then issue_number DESC
  B = all remaining open non-PR issues, ordered created_at DESC, then
      issue_number DESC
  scan A first; if NO A issue survives all frozen screens, scan B;
  take the first surviving issue.
```

### JUNK title predicate (frozen exact)

JUNK iff the title matches ANY of the following. Base: the exact
SPEC-AVAIL JUNK regex, byte-pinned to
`spec-avail-00/recovery-pack/build_candidate_pool.py`
(SHA-256 `99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3`),
reproduced verbatim:

```text
(\?\s*$)
|^\s*(cut|publish|release|bump|homebrew|update|merge|backport|rebase)\b
|registered successfully|revive|please|thanks|thank you|hello|welcome|spam|
build\(deps\)|dependabot|meta ai|app store|android|ios|windows phone|
issue #\d+ created|auto-generated|automated|created by github|saddle lake|
^\s*(how|why|when|which|what|can i|is it|does it|any plan|roadmap)\b
```

Plus frozen extensions, ALL executable as exact predicates:

```text
normalize_title(t) = t.lower().strip()

QUESTION_FORM (exact; operationalizes the SPEC-AVAIL-00
QUESTION_FORM_SCREEN as an executable predicate, not a grammar judgment):
  JUNK iff normalize_title(title) contains "?" OR starts with ANY of:
  how | why | when | which | what | can | could | is | are | do | does |
  should | would | may | might | any plan | roadmap | possible

META_OR_CONTRIBUTION (exact closed substring set):
  JUNK iff normalize_title(title) contains ANY of:
  please | thanks | thank you | hello | welcome | spam | any update |
  status | eta | roadmap | any plan

EMPTY_TITLE:
  JUNK iff normalize_title(title) == ""
```

No other JUNK condition exists. In particular, there is no human
grammatical-interrogative judgment and no undefined "non-task title"
category.

No discretionary title judgment after enumeration.

### pre-T0 base commit (frozen deterministic)

```text
base-commit search branch: repository default branch

base commit: the commit reachable on the default branch with
  commit timestamp < issue.created_at having the GREATEST commit timestamp;

timestamp tie: choose the lexicographically smallest full commit SHA.
```

This makes the SPEC-AVAIL collector's base-commit semantics
(`commits?until=<created_at>&per_page=1`, byte-pinned to
`build_candidate_pool.py` SHA-256
`99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3`)
fully deterministic by fixing the searched branch and the tie-break.

### acceptance_test_artifact_exists (frozen exact filename predicate)

```text
acceptance_test_artifact_exists = YES iff the frozen base tree contains at
least one path matching ANY of:

  test/**
  tests/**
  spec/**
  fixtures/**
  testdata/**
  *_test.*
  *_spec.*
  *.test.*

Evaluated from the filename inventory only. Test/spec/fixture CONTENT is
never inspected during Phase A. A README example or documentation snippet
is NOT an acceptance artifact.
```

## TOTAL FUNCTION statement

```text
candidate acquisition is a TOTAL FUNCTION of:
- frozen source order;
- issue metadata;
- frozen label matcher (TASK_LABEL_MATCH);
- frozen JUNK predicate (base regex + QUESTION_FORM / META_OR_CONTRIBUTION /
  EMPTY_TITLE, all exact);
- frozen filename inventory predicate (acceptance_test_artifact_exists);
- frozen base-commit rule (default branch, greatest pre-T0 timestamp,
  lexicographically smallest SHA on tie);
- frozen exclusion/provenance rules.

Given the same frozen repository state and issue metadata, each source
yields EXACTLY ONE candidate identity or NO_CANDIDATE.

No human tie-break or semantic judgment is permitted after candidate
enumeration begins.
```

## Pool and count

```text
candidate pool : 8-10 eligible tasks
selected       : exactly 6
```

If the mechanical acquisition yields fewer than 8 or more than 10 eligible
candidates, STOP with a protocol-visible HOLD (pool outside frozen bounds);
no discretionary adjustment.

## Frozen Phase-A selection function (deterministic)

```text
1. retain only candidates satisfying all frozen eligibility/exclusion rules;
2. satisfy >=3 domains;
3. satisfy max 2 workloads/domain;
4. order remaining candidates by the FIXED source-enumeration order above;
5. scan in that order and take the earliest candidate whose inclusion does
   not make the final >=3-domain / max-2-per-domain constraints impossible;
6. continue until exactly 6.

No discretionary tie-break after candidate enumeration.
```

## Allowed selection metadata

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

Do NOT deliberately pick "looks machine-actionable" issues; selection must
not inflate the expected success rate. Extraction later decides whether an
obligation is eligible.

## Exclusions (frozen)

```text
- all exact SPEC-AVAIL-00 C01-C11 v2 tasks:
    arran4/golang-ical#26   dateutil/dateutil#1472   go-yaml/yaml#1071
    BurntSushi/toml#451     go-playground/validator#1575
    validatorjs/validator.js#2863   scylladb/go-set#18
    google/diff-match-patch#157     go-task/task#2972
    cli/go-gh#191   mattn/go-sqlite3#1447
- SPEC-AVAIL-00 v1-only task identities that entered provenance/selection:
    golang-ical#143  dateutil#1548  toml#470  validator#1595  go-gh#279
- any exact workload previously inspected in ANY ALVA evidence packet.
```

## Capture-before-selection

```text
All eligible candidates are byte-captured (issue/task-brief snapshot +
full comment thread + repo snapshot at the pre-T0 base commit) and hashed
BEFORE final selection, per the SPEC-AVAIL Phase-A-v2 discipline.
```

## Selection record

```text
CANDIDATE-MANIFEST / CAPTURE-MANIFEST / PHASE-A-SELECTION /
PHASE-A-SELECTION-AUDIT / PHASE-A-FREEZE (metadata-only; non-selected
candidates preserved as negative provenance).
```
