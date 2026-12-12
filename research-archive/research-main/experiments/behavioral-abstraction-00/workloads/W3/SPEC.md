# W3 — Support-Ticket Router

Domain specification only. This document defines what a correct program must
do; it says nothing about how any language should implement it.

## Task objective

Given structured support tickets, validate each ticket, assign it to exactly
one routing queue, compute a numeric priority, and reject invalid tickets
with a reason.

## Inputs and types

```text
tickets: list of tickets
  id               : string (non-empty, unique within input)
  type             : "incident" | "request" | "change"
  severity         : "low" | "medium" | "high" | "critical"
  product          : "billing" | "api" | "web" | "mobile" | "core"
  customer_tier    : "standard" | "premium" | "enterprise"
  contract_required: boolean
```

## Outputs and types

```text
{
  routes:   [ { id, queue: string, priority: integer 1..4 } ],
  rejected: [ { id, reason } ]
}
```

## Deterministic semantics (rules)

```text
R1  Validation, in this order; the first failure decides the reason:
      missing/empty id                    -> "invalid_id"
      type not in the three allowed       -> "invalid_type"
      severity not in the four allowed    -> "invalid_severity"
      product not in the five allowed     -> "invalid_product"
      customer_tier not in the three      -> "invalid_tier"
      contract_required == true and
      customer_tier == "standard"         -> "contract_missing"
R2  Queue assignment (valid tickets only):
      severity == "critical"              -> "sev1"
      type == "incident" and severity == "high" -> "sev2"
      type == "incident"                  -> "ops"
      type == "request"                   -> "requests"
      type == "change"                    -> "change"
    Product does not affect the queue. Critical overrides type.
R3  Priority: base by severity: critical=1, high=2, medium=3, low=4.
    If customer_tier is "premium" or "enterprise", subtract 1 (minimum 1).
R4  routes output is sorted by (priority ascending, id ascending).
R5  Empty tickets list -> routes [] and rejected [].
R6  Every valid ticket appears exactly once in routes; every invalid ticket
    appears exactly once in rejected; no ticket appears in both.
R7  Deterministic: identical input always produces identical output.
```

## Invariants

```text
I1  Partition per R6.
I2  Priority is always in 1..4.
I3  Rejection reasons come only from the R1 vocabulary.
```

## Examples

```text
tickets: [{id:"T1", type:"incident", severity:"high", product:"api",
           customer_tier:"standard", contract_required:false}]
=> routes: [{id:"T1", queue:"sev2", priority:2}], rejected: []
```
