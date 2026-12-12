# Task: H11 — Candidate normalization: stable filter + dedup + ordering

> Held-out RFC-0005 suite · Shape: Collection/data transformation (1/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic candidate-normalization
module (`h11.dispatch`). Candidates have `id`, `zone`, `score`, `seq`, and
`active`. The current `normalize` keeps only active candidates and sorts them
by score descending (ties keep input order); it does **not** remove duplicate
ids and does not apply a secondary tie-break. The program is driven by the
environment variable `H11_SCENARIO` and prints deterministic lines.

## Required change

Extend `normalize` to the full contract:

1. keep only `active = true`;
2. when the same `id` appears more than once, keep only the **best** record
   (higher `score` wins; equal score -> smaller `seq` wins; fully identical
   records -> first occurrence);
3. order the result by `score` **descending**;
4. on equal score, order by `seq` **ascending**;
5. records that rank fully equal must keep their **original stable order**.

The result still contains multiple distinct ids (this is not a
best-candidate pick). Empty input produces the fixed output `EMPTY`.

## Verification

The hidden verifier drives the compiled program through scenarios (including
permuted input arrangements) and checks exact output lines: filtering,
dedup identity, dedup winner selection, primary ordering, tie-break ordering,
stability, and empty behavior.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
