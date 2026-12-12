# SPEC-AVAIL-00 — Phase B Extraction Lock

```text
status           : FROZEN_BEFORE_UNSEAL
authorization    : SPEC_AVAIL_PHASE_B_AUTHORIZED (protocol owner)
lock_date        : 2026-08-24
phase_a_v2_freeze: PHASE-A-V2-FREEZE.md (commit a1b0b70; READY_FOR_REVIEW)
taxonomy         : CODING-TAXONOMY.md (frozen bytes B63EBF3C…, git 372e779)
checking baseline: cd73ae8 — NOT inspected during Phase B (frozen for Phase C)
```

This lock is committed BEFORE any selected bundle is unsealed. It fixes the
extraction stopping rule and evidence boundary with zero outcome knowledge.

## 1. Evidence universe

```text
Phase B may use ONLY the frozen local bytes of W1-W6.
No live GitHub fetch, web lookup, updated repository state, later commit,
or replacement task artifact may be used.
```

## 2. Hash gate

```text
Before semantic inspection of each workload, recompute:
- whole-bundle SHA-256;
- every member SHA-256 recorded in CAPTURE-MANIFEST.md.

Any mismatch:
  HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE
and stop before extracting that workload.
```

## 3. Extraction target

```text
Extract every explicit correctness-relevant semantic proposition supported
by authoritative task semantics in the captured bundle.

Do not extract an obligation merely because:
- the compiler could check it;
- the implementation suggests it;
- it would strengthen one diagnostic class;
- it appears in another workload.
```

## 4. Atomicity

```text
One independently violable semantic proposition = one obligation.
Split only when one proposition can fail while another remains satisfied.
```

## 5. Deduplication

```text
Equivalent semantic propositions across multiple artifacts remain ONE
obligation with multiple source records.
```

## 6. Source handling

```text
For every candidate semantic source record:
record artifact identity/path/location and its role in the extraction
evidence.

Supporting evidence never overrides authoritative evidence.

Where authoritative sources conflict:
  SOURCE_CONFLICT

Where authoritative semantics do not determine one obligation:
  SOURCE_AMBIGUOUS

Do not choose a convenient interpretation.
```

## 7. Completeness / stopping rule

```text
Phase-B extraction for a workload is complete only when every authoritative
semantic source inspected for that workload has a disposition:

  OBLIGATION:<id>
  DUPLICATE_OF:<id>
  NON_NORMATIVE
  SUPPORTING_ONLY
  SOURCE_CONFLICT:<id>
  SOURCE_AMBIGUOUS:<id>

No authoritative semantic source may simply be omitted.

The source-by-source disposition table is the extraction-completeness audit.
```

## 8. Phase-B-only fields

```text
Record during Phase B:
- obligation_id
- obligation_statement
- authoritative source(s)
- supporting source(s)
- exact captured evidence location
- source_status
- dedup provenance
- earliest_availability_class (all sources are pre-T0 captures)

DO NOT code yet:
- machine_actionable_pre_T0
- checking_system_visible_pre_T0
- current_checker_relation_support
- representation class
- acceptance/test encoding
- domain-knowledge requirement
- bottleneck class
- workload diagnosis
- packet outcome
```

## 9. No checking-system inspection

```text
Do not inspect or reason against cd73ae8 during Phase B.
The checking baseline remains frozen for Phase C.
```

## Terminal status

```text
If extraction cannot be completed or frozen without inventing semantics:
  HOLD_SPEC_AVAIL_PHASE_B_EXTRACTION
Otherwise stop exactly at:
  SPEC_AVAIL_PHASE_C_READY_FOR_REVIEW
```
