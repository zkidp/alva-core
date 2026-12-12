# Task: T02 — Invoice posting: aggregate all rejections instead of failing fast

> CONFIRMATORY-01 held-out suite · Pilot 2 · Shape: Result/error propagation.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic invoice-posting module
(`t02.billing`). Invoices have an `id`, an `amount`, and an `account`. A
validation step classifies each invoice with exactly one deterministic
outcome:

```text
amount < 1                -> E_T02_BAD_AMOUNT
account is empty          -> E_T02_NO_ACCOUNT
amount > 1000             -> E_T02_OVER_LIMIT
otherwise                 -> valid
```

The current posting policy is **fail-fast**: invoices are processed in input
order; the first rejected invoice stops the run, and no later invoice is
considered. Accepted invoices print `POST <id>`, rejected invoices print
`REJECT <id>: <reason>`, and the run finishes with a result line.

The program is driven by the environment variable `T02_SCENARIO` and prints
deterministic lines.

## Required change

Change the posting policy from fail-fast to **aggregate**: every invoice in
the input must be validated and reported, even after a rejection. For each
invoice in input order:

- valid invoice -> `POST <id>`;
- rejected invoice -> `REJECT <id>: <reason>` (reason is exactly one of the
  three codes above);

and after all invoices, exactly one result line:

- zero rejections -> `RESULT OK`;
- otherwise -> `RESULT FAIL <n>` where `n` is the total number of rejected
  invoices.

The classification rules, the per-line formats, the `EMPTY` behavior (an empty
invoice list prints `EMPTY`), and the input order must not change. No
rejection may be silently dropped, and no invoice may be skipped because an
earlier one failed.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T02_SCENARIO` and checks exact output lines: the all-valid set, a mixed
set with two different rejection reasons, a set with all three rejection
reasons, and empty behavior.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
