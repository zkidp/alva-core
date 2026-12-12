# 01B-R2 — Rules / policy engine

## Objective

Evaluate a set of prioritized rules against a subject record and produce a
deterministic decision with accumulated flags. Exercises: condition
evaluation, priority ordering, deny-overrides semantics, flag accumulation,
default handling.

## Input

```json
{
  "rules": [
    { "id": "r1", "priority": 10,
      "if": { "field": "amount", "op": "gt", "value": 1000 },
      "then": "deny" },
    { "id": "r2", "priority": 20,
      "if": { "field": "region", "op": "eq", "value": "cn" },
      "then": "flag:cn" },
    { "id": "r3", "priority": 5,
      "if": { "field": "status", "op": "eq", "value": "vip" },
      "then": "allow" }
  ],
  "subject": { "amount": 5000, "region": "cn", "status": "vip" },
  "default": "allow"
}
```

## Condition ops

```text
eq / ne          scalar equality (numbers and strings compared as-is; no coercion)
gt / gte / lt / lte   numeric comparison (non-numeric subject value -> false)
in / not_in      value is a list; subject field must equal one of / none of them
```

Conditions reference `subject.<field>` by name; a missing field makes the
condition false. A rule matches iff ALL its conditions match (a rule has
exactly one `if` with one op; conjunctive rules are expressed as multiple
rules — no nested boolean logic in R2).

## Effects

```text
allow          contributes allow
deny           contributes deny (always decisive)
flag:<label>   appends label to flags; contributes nothing to decision
```

## Semantics

1. Evaluate every rule against the subject; keep matched rules.
2. Order matched rules by priority descending; ties by rule id ascending
   (deterministic).
3. If any matched rule has effect `deny` -> decision `deny`.
4. Else if at least one matched rule has effect `allow` -> decision `allow`.
5. Else -> `default` (field `default`, "allow" or "deny").
6. `flags` = labels from all matched `flag:*` rules, in evaluation order.
7. `matched` = ids of all matched rules, in evaluation order.

## Output

```json
{ "decision": "deny",
  "matched": ["r1", "r3"],
  "flags": ["cn"],
  "default_applied": false }
```

## Determinism

Same input -> byte-identical output. Priority and id ordering fixed;
no dependence on input rule order.
