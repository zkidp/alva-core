# SPEC-AVAIL-00 — Protocol Deviations (paper-writing memo)

> Documentation aid for Method / Threats writing. This is NOT paper prose
> and NOT part of the experimental record's frozen files; it summarizes
> where the real deviations are recorded so the paper can disclose them
> honestly. Packet terminal status: `SPEC_AVAIL_00_CLOSED_MIXED`.

## Deviation 1 — Phase A selection amendment (pre-outcome)

```text
record      : phase-a-v2/PHASE-A-V2-SELECTION-AMENDMENT.md
commits     : c885c6b (indeterminate execution, retained) ->
              ea0f98a (amendment + final selection) ->
              a1b0b70 (Phase-A-v2 freeze)
kind        : PRE_OUTCOME_SELECTION_AMENDMENT
```

Facts for paper:

```text
- The frozen workload-selection protocol proved under-specified for an
  overfull top completeness tier (7 S4-HIGH candidates, exactly 6 slots).
- Before any task semantics were unsealed or any diagnostic coding was
  performed, a procedural amendment resolved ties using the pre-existing
  candidate-source enumeration order (S4-TIEBREAK-01).
- Issue A (question-form title screen) was treated as a clarification of a
  pre-v2 execution rule, not a new rule.
- The original indeterminate execution record is retained.
```

Suggested honest statement (adapt, do not copy verbatim):

> During the prospective Phase-A rerun, the frozen workload-selection
> protocol proved under-specified for an overfull top completeness tier.
> Before any task semantics were unsealed or any diagnostic coding was
> performed, we recorded a procedural amendment that resolved ties using
> the pre-existing source enumeration order. The original indeterminate
> execution record is retained.

## Deviation 2 — Phase C zero-adjudicable gate clarification (pre-checker)

```text
record      : phase-c/PHASE-C-ENTRY-GATE-CLARIFICATION.md
commit      : 0feb45b
kind        : PRE_CHECKER_GATE_CLARIFICATION
```

Facts for paper:

```text
- The Phase-B denominator produced a workload (W1) with zero adjudicable
  obligations because its sole obligation was SOURCE_AMBIGUOUS.
- Pure set logic would have vacuously made W1 CURRENTLY_SUPPORTED_WORKLOAD.
- Before inspecting the checking baseline, we froze the interpretation:
  CURRENTLY_SUPPORTED_WORKLOAD requires >=1 adjudicable obligation; a
  zero-adjudicable workload is NOT CODEABLE for packet-level diagnostics.
- No packet threshold or outcome rule was changed.
```

Suggested honest statement (adapt):

> One workload had zero adjudicable obligations because its sole obligation
> was source-ambiguous. To prevent a vacuous "currently supported"
> classification, we recorded a pre-checker clarification that a
> zero-adjudicable workload is not codeable for packet-level diagnostic
> purposes. No threshold or outcome rule changed.

## Deviation 3 — Phase C aggregate count erratum (reporting only)

```text
record      : phase-c/PHASE-C-COUNT-ERRATUM.md
commit      : c4c261f
kind        : PHASE_C_REPORTING_COUNT_ERRATUM
```

The freeze's aggregate `machine_actionable_pre_T0` line mis-reported W4-1 as
NO while both the C1 coding and the freeze's own row-level table froze it as
YES. A follow-up erratum corrected the aggregate (YES=3, PARTIAL=4, NO=0);
no row-level coding changed. Phase D consumed the row-level values plus the
erratum.

## Outcome to report as itself

```text
packet outcome : MIXED
```

The packet does NOT support "ingestion dominates": only W3 is
INGESTION_DOMINANT (1/6 workloads); pooled obligation counts are not a
replication unit. Report MIXED as the result; do not reinterpret it as an
ingestion win.
