# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase A Execution Erratum

```text
status:
  NORMATIVE_BOUNDARY_REPLICATION_00_PHASE_A_PENDING_EXECUTION_ERRATUM

date: 2026-08-24
```

## executed_tool

```text
normative-boundary-replication-00/tools/acquire_pool_phase_a.py
execution commit : e4a2ab1
git blob         : 5dddd87aac94c498d6a22ee3b0d54273d81c661e
```

## deviation

```text
The implementation selected the FIRST non-JUNK issue (in A, then B) before
checking the base-commit / acceptance screens, rather than continuing to
scan until the first issue surviving ALL frozen screens (JUNK AND
pre-T0-base-commit AND acceptance AND exclusions AND preservability).

Frozen total function: first surviving issue across all screens.
Executed function:    first non-JUNK issue; if that issue later fails a
                      screen, the source becomes NO_CANDIDATE (no further
                      scan).
```

## observed impact

```text
NONE.
```

## reason

```text
- C01..C11: for every eligible source, the first non-JUNK candidate
  subsequently passed the pre-T0 base-commit screen, the acceptance
  filename screen, and byte capture. A frozen scanner continuing to the
  same screens would stop at the same issue.
- miekg/dns: no non-JUNK candidate existed at all (A and B both empty under
  the JUNK screen), so no later candidate could survive; NO_CANDIDATE is
  correct under both functions.
```

## selection

```text
unchanged:
  W1=C01 mitchellh/mapstructure#249
  W2=C02 google/go-cmp#338
  W3=C03 hashicorp/go-multierror#146
  W4=C04 pquerna/otp#115
  W5=C05 samber/lo#788
  W6=C06 spf13/afero#246
```

## rerun

```text
NO.
```

## semantic inspection before correction

```text
NO.
```

## Tooling-documentation defect (non-outcome)

```text
The tool docstring and string literals still carry stale
SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 names and the "pool must be 8-10"
text; the executed CODE uses this packet's no-upper-bound logic. This is a
tooling-documentation defect only; it does not affect the outcome.
```

## Adjudication

```text
protocol implementation exact match : NO
observed candidate identities affected: NO
eligible pool count affected          : NO
W1..W6 selection affected             : NO
Phase-A rerun required                : NO
semantic inspection contamination     : NO
```
