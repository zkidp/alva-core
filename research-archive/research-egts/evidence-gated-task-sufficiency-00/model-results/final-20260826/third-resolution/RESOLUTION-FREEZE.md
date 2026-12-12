# 00A UNC / LCR Third-Adjudication Resolution Freeze

```text
status                  : THIRD_RESOLUTION_FROZEN / VERIFIED
resolution_id           : THIRD_RESOLUTION_00A_UNC_LCR
authority               : frozen ANALYSIS-PLAN.md (SHA C724EDA5...A1ABBD)
inputs                  : two immutable initial records + frozen
                          PRE-RESOLUTION-COMPARISON (2657 disagreements)
procedure               : third adjudicator reviewed every disagreement
                          against frozen title/body, gold obligations and
                          ADJUDICATION-INSTRUCTIONS only; no voting, no
                          mechanical majority, no supporting material
```

## Resolution records

```text
RESOLUTION-RECORDS.json (LF-canonical SHA-256)
  d8287a2641da04ddb10ca52a4abf0e5739dad548cde034997d89bb7657f80218

records                : 2657 (UNC 1410 + LCR 1247)
status                 : RESOLVED

UNC final labels over resolved disagreements:
  UNC_NO_LICENSED 1245 | UNC_YES 146 | UNC_NO_NOT_NORMATIVE 17 | UNC_UNRESOLVED 2
LCR final labels over resolved disagreements:
  RECOVERS 839 | DOES_NOT_RECOVER 406 | LCR_UNRESOLVED 2

dispositions:
  ADOPT_ADJUDICATOR_1 1237 | ADOPT_ADJUDICATOR_2 1327 | THIRD_SYNTHESIS 93
```

The four UNRESOLVED units have frozen unit text truncated mid-sentence and
cannot be judged without guessing:

```text
UNC U05810 : "Incoming heartbeat handling that can"
UNC U05873 : "The detection should use"
LCR L12153 : "Incoming heartbeat handling that can"
LCR L12216 : "The detection should use"
```

They are retained as-is with the UNRESOLVED label and never contribute a
positive UNC/recovery count.

## Frozen input pins (unchanged)

```text
ADJUDICATION-INSTRUCTIONS.md     9d52d71f518cdf221cb88e4e0794de26e89adcdda010ae5f6362aff5416ecfc1
WORKLOAD-AUTHORITY.json          df4328bac8e36f497e7f66aacba1b554fcef364b2999ca55de77752ae3f56b00
UNC-UNITS.json                   29925bb5d12901da3d0609643cb07bf7f5ba5d746fc0c2c33a5116273ecbf1f7
LCR-UNITS.json                   e563ef82718c7814ca58d39b30eace93f026ab7712140201c6d1e1eaf1dc1353
OBSERVATIONS.jsonl               d47cd49affd65d66e6aebf391afe1942ddf0c06694169228d9ed745b3f6b978f
OCCURRENCES.jsonl                43ad522370c7bb6248f5ee4631d41477061fc951b187d894bd46f5d3f91edf36
PRE-RESOLUTION-COMPARISON.json   915cc800 (committed; see INPUT-FREEZE.md)
```

The initial adjudication records (`2a7268dc...`, `1dd882f2...`) were not
modified.  Only the third-adjudicator resolution was added.

## Mechanical propagation (post-resolution)

Final unit labels (agreed labels + third decisions) were propagated to every
observation/occurrence and written as new files (frozen inputs untouched):

```text
RESOLVED-OCCURRENCES.jsonl  7223 rows (adds unc_label + lcr_labels per row)
RESOLVED-OBSERVATIONS.jsonl 3240 rows (adds unc_count_known / unc_positive_known
                              / unc_count_upper / unc_positive_upper / LCR
                              recovery opportunities per row)
```

Final unit-label census over ALL units (6328 UNC + 12671 LCR):

```text
UNC: UNC_NO_LICENSED 3290 | UNC_YES 2401 | UNC_NO_NOT_NORMATIVE 635 | UNC_UNRESOLVED 2
LCR: RECOVERS 1500 | DOES_NOT_RECOVER 11169 | LCR_UNRESOLVED 2
```

## Final results

```text
FINAL-RESULTS.json / FINAL-RESULTS.md  (model-results/final-20260826/)
  normative metrics per model x condition (Conditions 1-4):
    UNC-Task Incidence (run-level lower/upper bounds)
    UNC-Commitment Ratio (known + upper bound)
    Licensed-Commitment Recall (run-level primary + task-level union)
    task-level UNC sensitivity (>=2 of 3 runs)
    compliance-restricted sensitivity
    per-domain UNC incidence; obligation-recognition descriptives
  ACTION metrics unchanged (frozen ACTION scoring, Conditions 2-4)
```

This freeze changes no run, raw response, Dataset A gold record, prompt,
analysis plan, unit file, observation/occurrence input, or initial
adjudication record.  It authorizes no new model request.
