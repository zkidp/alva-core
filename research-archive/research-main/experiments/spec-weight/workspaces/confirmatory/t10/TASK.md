# Task: T10 — Exam grading: reuse the single-item rule for a list API

> CONFIRMATORY-01 held-out suite · Wave 4 · Shape: behavior-preserving
> restructuring.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic exam-grading module
(`t10.exam`). An answer sheet has an `id` and three boolean answers `q1`,
`q2`, `q3`. The grade rule:

```text
total = (q1 ? 1 : 0) + (q2 ? 2 : 0) + (q3 ? 4 : 0)
total 0      -> "none"
total 1..3   -> "low"
total 4..6   -> "mid"
total 7      -> "full"
```

The single-item API `score_one` prints `SCORE <id> <level>`. The program is
driven by `T10_SCENARIO` and prints deterministic lines.

## Required change

Restructure so the grade rule lives in **one shared place** and a new list
API reuses it:

1. Extract the level computation into a shared `level_of(q1, q2, q3)`
   function;
2. `score_one` must use `level_of` and keep its exact output;
3. Add a new `score_all(answer_sheets)` API that applies the **same**
   `level_of` rule to every sheet and prints `SCORE <id> <level>` per sheet,
   followed by `TOTAL <n>`.

The single-item behavior must be fully preserved (same levels for every
possible answer combination), and the list must not reimplement the rule
with different boundaries.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T10_SCENARIO` and checks exact output lines: preserved single-item grading
at every level boundary, and list output that matches the shared rule for
each sheet (including the 0/1/3/4/6/7 totals).

The workspace exposes only the program state and this task; the verifier is
not visible to you.
