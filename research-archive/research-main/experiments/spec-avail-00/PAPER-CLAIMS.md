# SPEC-AVAIL-00 — Paper Claims Lock

> Purpose: fix what this packet licenses the paper to say, and what it does
> not, before any prose is written. Same role for Paper 3 that
> `P0-00-friction-recoding` played for Paper 2.
>
> Packet terminal status: `SPEC_AVAIL_00_CLOSED_MIXED` (`phase-d/DECISION.md`).
> Frozen snapshot: `72d7934` / tag `spec-avail-00-final`.
>
> **No claim below authorizes a language, compiler, or checker feature.**

---

## 1. The frozen numbers

Every number the paper may report, with its source.

```text
workloads selected              6        phase-a-v2/PHASE-A-V2-FINAL-SELECTION.md
  eligible pool                 10
  distinct domains selected     6
  completeness tier             all HIGH
  selection rule                S4-TIEBREAK-01 (source-enumeration order)

obligations extracted           10       phase-b/W{1..6}-OBLIGATIONS.md
  adjudicable                   7        (SOURCE_CONSISTENT)
  non-adjudicable               3        SOURCE_AMBIGUOUS: W1-1, W5-1, W6-2

adjudicable coding              phase-c/C1-, C2-
  machine_actionable  YES       3
  machine_actionable  PARTIAL   4
  machine_actionable  NO        0
  checking_system_visible       0 / 7 YES
  checker_relation_support      0 / 7 YES

bottleneck classes              phase-d/DECISION.md
  AVAILABILITY_BLOCKED          0
  INGESTION_BLOCKED             3        W3-1, W3-2, W4-1
  CHECKING_CAPABILITY_BLOCKED   0
  PARTIAL_UNRESOLVED            4        W2-1, W4-2, W5-2, W6-1
  CURRENTLY_SUPPORTED           0

workload diagnosis
  W1  NON-CODEABLE      (zero adjudicable obligations)
  W2  MIXED
  W3  INGESTION_DOMINANT
  W4  MIXED
  W5  MIXED
  W6  MIXED
  codeable                      5 / 6

packet outcome                  MIXED
```

The six workloads are **externally authored real issues**, sealed with
whole-bundle SHA-256 before any semantics were read:

```text
W1  arran4/golang-ical#26          calendar serialization / jCal RFC 7265
W2  go-yaml/yaml#1071              serialization / multiline whitespace
W3  BurntSushi/toml#451            configuration syntax / duplicate keys
W4  go-playground/validator#1575   validation / error propagation
W5  validatorjs/validator.js#2863  datetime validation / RFC 3339
W6  go-task/task#2972              remote include / credential masking
```

Checking baseline: `alva-core` `cd73ae8`.

---

## 2. The diagnostic cascade (state it explicitly; the headline depends on it)

```text
machine_actionable = NO                          -> AVAILABILITY_BLOCKED
machine_actionable = YES, visible = NO           -> INGESTION_BLOCKED
both YES, relation_support = NO                  -> CHECKING_CAPABILITY_BLOCKED
all three YES                                    -> CURRENTLY_SUPPORTED
PARTIAL on a decisive field                      -> PARTIAL_UNRESOLVED
                                                    (denominator only)
```

Measurement unit = obligation. **Replication unit = workload.** Pooled
obligation counts never determine a packet outcome
(`DIAGNOSTIC-GATES.md`).

---

## 3. LICENSED claims

Each may be written; the evidence pointer is binding.

### L1 — No bottleneck class reached the dominance threshold

> Across six independently authored held-out workloads, no single bottleneck
> class reached the predeclared dominance threshold; the packet outcome is
> MIXED.

`phase-d/DECISION.md`. Threshold was `>= 4/6 workloads across >= 3 domains`,
frozen before workload selection.

**Guard — narrowed 2026-08-24 after `AUDIT-01`.** This claim is arithmetic and
must never be read as evidence that bottlenecks are *heterogeneous*. Per
`phase-d/PHASE-D-DERIVATION.md` STEP 2, **no workload anywhere in the packet
contains two competing bottleneck classes**; `INGESTION_BLOCKED` is the only
positive class ever assigned. Three of the four MIXED workloads (W2, W5, W6)
are MIXED because their single adjudicable obligation was
`PARTIAL_UNRESOLVED`, which by construction enters no class. Three of the five
codeable workloads rest on **one** adjudicable obligation each.

Any text using L1 must state the mechanism — that most adjudicable obligations
could not be assigned to any class — and must **not** deny that the study was
underpowered. With `n = 1` in three workloads it is underpowered, and saying
otherwise is the overclaim the protocol exists to prevent. Note also that the
`>= 3 domains` half of the threshold never binds: the design is one workload
per domain, so any three workloads satisfy it.

### L8 — Most extracted obligations could not be placed in the cascade at all

> Seven of ten obligations extracted from real third-party issue reports could
> not be placed in the diagnostic cascade: three were not settled by their own
> sources, and four were actionable only for the examples they contained. Three
> of ten were classified, all as ingestion-blocked.

`phase-c/C1-SPECIFICATION-CODING.md` (3 source-ambiguous, 4
`PARTIAL_UNRESOLVED`) + `phase-d/PHASE-D-DERIVATION.md`. Added 2026-08-24; this
is the paper's **primary** claim, with L1/L3 demoted to secondary.

**Why this claim and not L1.** Both source ambiguity and partial actionability
are adjudicated against the sealed bundle alone, **before the checking
baseline is consulted**. They are therefore properties of the issue reports,
not of the baseline, and are not exposed to the ecosystem-mismatch objection
in §5 that weakens L2 and L3. L8 is also immune to the underpowering that
constrains L1, because it is a count over obligations rather than a
replication verdict over workloads.

### L2 — Absence of a checking relation is not evidence that checker capability is the limiting factor

> All seven adjudicable obligations lacked a supporting checker relation, yet
> none was classified as checking-capability-blocked, because in all seven the
> semantic content was not visible to the checking system in the first place.

`phase-c/C2-CHECKER-CODING.md` (7/7 NO on both fields) + cascade in
`CODING-TAXONOMY.md`. **This is the paper's strongest single claim.**

### L3 — Ingestion was the only positively classified bottleneck, and it did not replicate

> Ingestion was the only bottleneck class to receive any positive
> classification (3 of 7 adjudicable obligations), but it reached workload
> dominance in only one of six workloads and therefore did not meet the
> predeclared replication threshold.

`DECISION.md`. Must always carry the second clause.

### L4 — Machine-actionability is not binary

> Four of seven adjudicable obligations were coded PARTIAL on machine
> actionability and resolved to no positive bottleneck class. Between a
> natural-language task and a machine-actionable semantic relation lies a
> partial-actionability region that a binary present/absent coding would have
> forced into a false verdict.

`phase-c/C1-SPECIFICATION-CODING.md`. Concrete instances: W2's round-trip
example is an executable oracle while the general YAML multiline rule is not
in the bundle; W6's credential-masking obligation is checkable but depends on
an unfrozen notion of which URL component counts as a credential.

### L5 — Source ambiguity is a first-class measurement outcome

> Three of ten extracted obligations were source-ambiguous and were excluded
> from both dominance numerators and adjudicable denominators rather than
> being resolved by the researcher.

`DIAGNOSTIC-GATES.md` denominator definitions. One workload (W1) became
non-codeable as a result, and that is reported rather than repaired.

### L6 — External workload provenance

> The six workloads are externally authored issues from six distinct
> third-party open-source projects, drawn from a frozen candidate pool by a
> predeclared tie-break rule, and sealed by whole-bundle hash before any task
> semantics were read.

`phase-a-v2/PHASE-A-V2-FINAL-SELECTION.md`, `CAPTURE-MANIFEST.md`.
**This is the packet's main methodological advance over the prior papers,
whose tasks and language were researcher-authored. Say it explicitly.**

### L7 — Diagnosis before engineering

> The contribution is a bottleneck-diagnostic procedure applied before
> checker engineering, not a proposal for stronger checking.

---

## 4. FORBIDDEN claims

Each is refuted or unlicensed by the frozen evidence.

| Do not write | Why |
|---|---|
| "Ingestion is the bottleneck" / "ingestion dominates" | 1/6 workloads only; pooled counts are not a replication unit |
| "Specification availability is solved" | `AVAILABILITY_BLOCKED = 0` is a *cascade position*, not a sufficiency finding; 4/7 were only PARTIAL actionable |
| "The checker is sufficient" / "checker capability is not a problem" | 7/7 relation support was NO; the packet only declines to *name* it the limiting factor |
| "Stronger checking would have excluded these errors" | `ERROR-EXCLUSION-BOUNDARY.md`: no frozen fault corpus; efficacy DEFERRED |
| Any claim that a feature, contract system, refinement type, spec DSL, or checker extension should be built | `DIAGNOSTIC-GATES.md` consequence rule: no outcome authorizes a change in this packet |
| "Real-world semantic checking is limited by X" | 6 workloads, 6 domains, one checking baseline — no population claim |
| Reporting 3 INGESTION_BLOCKED as the headline number | Obligation counts are the measurement unit, not the replication unit |
| Calling PARTIAL_UNRESOLVED a fifth bottleneck class | `CODING-TAXONOMY.md` explicitly forbids this |
| "The bottleneck is heterogeneous across workloads" | Added 2026-08-24 (`AUDIT-01` A1). No workload contains two competing classes; only one positive class was ever assigned. MIXED is arithmetic, not heterogeneity |
| "The study was not underpowered to locate a uniform bottleneck" | Added 2026-08-24 (`AUDIT-01` A1). Three workloads have `n = 1` adjudicable obligation and 7/10 obligations are unclassifiable. It was underpowered |
| Any visibility or checker-relation result stated without the baseline's character | Added 2026-08-24 (`AUDIT-01` A2). The baseline is a general-purpose static checker with no parser, domain library, or interface for any workload's domain; its frozen domain-term scan returns zero hits. `checking_system_visible_pre_T0 = NO` for 7/7 must be reported together with that fact |
| Presenting MIXED as independent of the partial rate | Added 2026-08-24 (`AUDIT-01` A3). `PARTIAL_UNRESOLVED` enters no numerator, so with 4/7 partial, MIXED was near-forced before any checker-side coding |

---

## 5. The objection the paper must pre-empt

A reviewer will observe that the cascade makes `CHECKING_CAPABILITY_BLOCKED`
structurally hard to reach: it requires actionability **and** visibility to be
YES first. With a checking system that exposes no ingestion path, that class is
close to unreachable by construction.

This is correct and must be disclosed, not defended away. The honest framing:

> The cascade is a causal ordering, not a scoring scheme: a checker cannot be
> held responsible for failing to check semantics it cannot observe. The
> consequence is a scope limit we state directly — **this design cannot
> identify checker-capability bottlenecks in a system whose ingestion path is
> absent**, and the result should be read as locating the failure upstream of
> the checker rather than as an assessment of checker quality.

Without this paragraph, L2 reads as a definitional trick.

---

## 6. Deviations to disclose (all recorded, all pre-outcome or reporting-only)

From `PAPER-DEVIATIONS-NOTE.md`:

| # | What | Kind | Record |
|---|---|---|---|
| 1 | Selection protocol under-specified for an overfull HIGH tier (7 candidates, 6 slots); tie resolved by source-enumeration order | `PRE_OUTCOME_SELECTION_AMENDMENT` — before any semantics unsealed | `phase-a-v2/PHASE-A-V2-SELECTION-AMENDMENT.md` |
| 2 | Zero-adjudicable workload would have been vacuously "currently supported"; clarified to NOT CODEABLE | `PRE_CHECKER_GATE_CLARIFICATION` — before checking baseline inspected | `phase-c/PHASE-C-ENTRY-GATE-CLARIFICATION.md` |
| 3 | Freeze aggregate mis-reported W4-1 machine-actionability as NO; row-level coding was YES throughout | reporting erratum only | `phase-c/PHASE-C-COUNT-ERRATUM.md` |

None changed a threshold or an outcome rule. Deviation 3 changed an aggregate
line, not a row.

---

## 7. What this packet does not answer

Open, and must be named as open:

```text
- whether better specification representation would raise actionability
- whether an ingestion interface would change outcomes
- whether checker capability matters once the upstream stages pass
- whether any of this excludes real faults        (DEFERRED, needs a frozen
                                                   fault corpus)
- whether the distribution holds outside these 6 issues / 6 domains
```

---

## 8. Relationship to Paper 2

Paper 2 asks *should the core grow?* This packet asks *before strengthening
checking, where is the bottleneck?* They share the evidence-gate discipline
and the "rejection is a result" stance, but the units, workloads, and
questions differ.

Paper 2 is frozen (`paper2-content-freeze-20260823`). **Do not fold this
packet into it.** Cite it as prior context only.
