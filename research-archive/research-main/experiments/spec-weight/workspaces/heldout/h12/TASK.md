# Task: H12 — Ledger: grouped aggregation with deterministic projection

> Held-out RFC-0005 suite · Shape: Collection/data transformation (2/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic ledger module
(`h12.ledger`). Entries have `category`, `amount`, and `valid`. The current
`report` produces one `<category>:<sum>` line per category in **first-seen
order** (valid entries only, no counts, no sorted projection). The program is
driven by the environment variable `H12_SCENARIO` and prints deterministic
lines.

## Required change

Change `report` to a **grouped aggregation with a deterministic projection**:

```text
<category>:<count>:<sum>
```

Requirements:

- only `valid` entries participate;
- each category gets its own count and sum;
- categories are emitted in **lexicographic order** (so the output is
  deterministic regardless of input order);
- an empty input (or no valid entries) produces exactly the fixed line
  `EMPTY`;
- negative amounts participate with their real value (they are not filtered);
- multiple entries in the same category accumulate correctly.

## Verification

The hidden verifier drives the compiled program through scenarios (including
permuted input arrangements) and checks exact output lines: filtering,
per-category count and sum, lexicographic projection, empty behavior,
negative amounts, and accumulation.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
