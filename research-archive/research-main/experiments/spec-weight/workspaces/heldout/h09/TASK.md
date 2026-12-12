# Task: H09 — Request processor: preserve error provenance across the call chain

> Held-out RFC-0005 suite · Shape: Error-handling evolution (1/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic request processor (single
module `h09.importer`) with a three-stage pipeline:

```text
parse_request -> lookup_item -> calculate_quote
```

exposed through a public `process_request`. The result type is already
`result Quote string`; **do not change any return type**. The current error
semantics are coarse: every failure collapses to a generic `E_H09_FAILED` at
the public boundary, losing which stage failed and why.

The program is driven by the environment variable `H09_SCENARIO` and prints
deterministic lines.

## Required change

Give failures **stage-specific identity** and preserve it through the chain:

```text
parse_request failure  -> error text starts with E_H09_PARSE:
lookup_item failure    -> error text starts with E_H09_NOT_FOUND:
calculate_quote failure -> error text starts with E_H09_QUOTE:
```

Requirements:

- each failure keeps a meaningful diagnostic payload after the prefix (the
  offending request / item id / condition);
- the public boundary must **propagate the exact stage error** — no
  swallowing, no reclassification to a generic code;
- no generic `E_H09_FAILED` remains on any of those failure paths;
- success behavior is exactly unchanged (`QUOTE=<total>` for the same input).

## Verification

The hidden verifier drives the compiled program through scenarios and checks
exact output lines: parse/not-found/quote error identity, payload
preservation, absence of the generic code, and unchanged success.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
