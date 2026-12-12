# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — RESOLVER-CLEAN REVIEW-FAILED

```text
type       : additive post-replay review marker
scope      : FIRST CLEAN REPLAY ONLY
date       : 2026-08-25
reviewer   : post-replay reviewer (this thread)
status     : REJECTED (first clean replay) — NOT ACCEPTABLE AS CLEAN REPLAY
```

## Scope pin (FIRST CLEAN REPLAY ONLY)

```text
This marker applies ONLY to the FIRST clean replay attempt:
  commit        : 77f7235 (post-replay review REJECTED)
  output record : resolver-clean/RESOLUTION-RECORDS.json at that time
                  (SHA b4b99f5df633c356befa6b10b24ada515dfc2516a4a511b2980ae185afc3a6c6)
  reasons       : (a) isolation leak — task book instructed running the
                  pre-fix validator, which printed the SUPERSEDED aggregate
                  (A=47 B=96 C=43) and hash (79358D38...) to the executor;
                  (b) data defects — 177/186 candidate_id mismatch vs
                  manifest; B048 count/validity contradiction.

It does NOT apply to the SECOND clean replay (accepted; see
RESOLVER-CLEAN-FREEZE.md, clean replay commit 6b53a8e9...).
The second replay's resolver-clean/ outputs are a separate, accepted
artifact; this marker documents only the failed first attempt.
```

## Review outcome (checklist items)

```text
1. validator PASS (as run by executor) : INVALID — the tool it ran
   (pre-fix validate_resolution.py) ignored its argument and always
   validated the SUPERSEDED resolver record, printing that record's
   aggregate (A=47 B=96 C=43) and hash (79358D38...) regardless of input.
2. 186/186 total-function               : PASS (independent re-derivation)
3. counts self-consistency              : FAIL — B048 has
   valid_obligation_count=0 with an obligation marked validity=YES;
   177/186 candidate_id mismatch vs the frozen input manifest
4. disposition per addendum             : PASS (0 content-based violations
   after ID-normalization; THIRD_SYNTHESIS never equals one side)
5. input hashes from package            : PASS (match package reference;
   adj-2 = package-copy CRLF value)
6. isolation / information-flow         : FAIL — the executor was
   instructed (by the task book) to run the pre-fix validator, which
   printed the SUPERSEDED aggregate (A47/B96/C43) to it during the run;
   this contradicts the clean-executor isolation requirement.
7. freeze                               : NOT CREATED (correct)
8. replay comparison                    : NOT PERFORMED (disqualified)
9. STOP                                 : YES — redo required
```

## Consequence

```text
resolver-clean/ is retained as a failed attempt (immutable history). A
new clean replay is required with the FIXED task book (candidate_id /
count consistency requirements) and the FIXED validator (path-aware,
derives output from the submitted file). B-ORIGINAL-FINAL-GOLD remains
NOT AUTHORIZED.
```
