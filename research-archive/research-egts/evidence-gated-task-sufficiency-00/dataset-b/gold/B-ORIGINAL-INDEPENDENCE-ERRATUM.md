# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — B-ORIGINAL-INDEPENDENCE-ERRATUM

```text
type   : independence / provenance disclosure (additive; NO record bytes
         changed)
date   : 2026-08-25
branch : codex/evidence-gated-task-sufficiency-00
scope  : the "two independent adjudicators" claim in
         PRE-RESOLUTION-INITIAL-RECORDS-FREEZE.md, as it applies to
         adjudicator-2
```

## Finding

```text
adjudicator-1 and adjudicator-2 records were produced by the SAME executor
(one agent session) in two passes over the same frozen input manifest.

For 180/186 records, no documented exposure-specific override was made;
these records form within-executor two-pass consistency observations.
They are NOT treated as independent-adjudicator judgments.

For 6 records (B019, B055, B079, B131, B132, B184), adjudicator-2's
entries are DOCUMENTED INFORMED RE-ADJUDICATIONS relative to
adjudicator-1's conclusions, recorded in
adjudicator-2/OVERRIDES.jsonl. Each override carries its own full
reasoning (spans, gates, branch, note) and diverges from adjudicator-1
(no convergence toward agreement).
```

## Consequence

```text
The agreement metrics (exact class 180/186 = 96.77%; Cohen's kappa
0.939249) are WITHIN-EXECUTOR TWO-PASS agreement, NOT independent
inter-adjudicator agreement. They are descriptive of two-pass consistency
only.

Independence is an information-flow condition, not an outcome condition:
the same executor had already engaged the adjudication workflow, so none
of its second-pass entries are treated as protocol-level independent
judgments, and the existing comparison's disagreement set is NOT used to
seed the third-resolution step.

This does not change any record bytes or the comparison data. The
disagreement set (6) is real, and the third-resolution step will
adjudicate those 6 from title/body + frozen rules.
```

## Corrections to the initial-records freeze wording

```text
The freeze header "TWO_INDEPENDENT_INITIAL_RECORDS_FROZEN" and the
statement that both adjudicators "attested independence" are corrected by
this erratum as follows:
  adjudicator-1 : independent pass over the frozen manifest.
  adjudicator-2 : second pass by the same executor; within-executor
                  two-pass consistency on 180/186; 6 documented informed
                  overrides (OVERRIDES.jsonl). Not an independent
                  adjudicator under the frozen protocol.
```

## Additional provenance pins

```text
adjudicator-2/OVERRIDES.jsonl SHA-256
  7D46A48B9BFBDDC7C4C7526F32C56EB677E65F5EFB4F66329E83A1D62F37CC1C

PRE-RESOLUTION-COMPARISON.json SHA-256
  F57C616015438AA845ACD6265B2F5F9F160A477F2BC990EAF3E62172D7E78397
```

## Option for the protocol owner

```text
Accept the documented-override characterization of adjudicator-2
(recommended: honest, no convergence, comparison unaffected), OR require a
fresh blind second adjudication before the third-resolution step. The
third-resolution step must in either case adjudicate the 6 disagreements
from title/body + frozen rules.
```

## Unchanged

```text
adjudicator-1/INITIAL-ADJUDICATION.json (bade04af...)
adjudicator-2/INITIAL-ADJUDICATION.json (6fa6c448...)
PRE-RESOLUTION-COMPARISON.json (f57c6160...)
third resolution : NOT STARTED
```
