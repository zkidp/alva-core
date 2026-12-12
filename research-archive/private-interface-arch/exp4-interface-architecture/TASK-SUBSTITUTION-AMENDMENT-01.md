# TASK-SUBSTITUTION-AMENDMENT-01 (A12 -> A12R)

```text
trigger:             zero-model capability qualification (HIGH checkpoint)
model outcomes:      0
status:              A12-original retained as capability-gap evidence;
                     A12R is the tournament replacement (single frozen
                     candidate; no second replacement attempt)
```

## A12-original (retained, NOT deleted)

```text
id:        A12-original
status:    CAPABILITY-GAP (architectural finding, pre-run)
model runs: 0
reason:
  the current FULL-ALVA operation surface cannot address or mutate a
  function-parameter-type slot:
    - parameter type is a SLOT of the param node; no AEP op mutates slot
      children (change_field only sets fields)
    - parameter revisions are not exposed by inspect_function, so no
      field-level workaround is addressable
    - there is no remove/replace-param or param-type op
```

This is Experiment A's first meaningful architecture finding:

> During pre-run capability qualification, one planned high-coordination
> task was not expressible through the structured-mutation interface
> because function-parameter type slots were neither addressable nor
> mutable. We preserved this as a capability-coverage finding and replaced
> the task, before any model outcomes, to retain a balanced behavioral
> tournament.

## Replacement (A12R): cross-module guard/policy propagation

```text
fresh task          yes (not used in t01-t08 / FORMAL-72 / CONFIRMATORY-01 /
                     E3 / A01-A11)
HIGH coordination   yes
AFFORDANCE-NEUTRAL  yes (migrate_signature / rename_entity / set_effect
                     do not solve it)
dependent_sites >= 5 yes (5)
affected_modules >= 2 yes (3)
expressible by the existing frozen FULL tool surface  yes (probe-gated:
                     inspect + create_reference/literal/binary +
                     replace_expression, no new semantic operation)
no change to HYBRID affordance vocabulary            yes
```

Target structure (frozen):

```text
3 modules   (core, app1, app2)
5 dependent sites (core.check + guard1..guard4)
1 core predicate   (core.check: (>= (ref x) (int 1)))
4 dependent guard sites (guard1..guard4 inline the same predicate)
policy change: x >= 1  ->  x >= 0

fan_out = 4
affected_modules = 3
dependent_sites = 5
level = HIGH
affordance = NEUTRAL
```

Wrong variants (pre-registered):

```text
w1: only core.check updated; the four dependent guard sites not synced
w2: core + app1 updated; app2 (guard3, guard4) missed
```

Hidden verifier: checks all five predicate sites carry the new literal
(`body_literal_values == [0]`), preserving the 6 APPLICABLE / 6 NEUTRAL
balance.

## Gate before authoring

The FULL-surface capability probe (inspect -> create_reference/literal/
binary -> replace each guard -> check -> commit, no new tools) must PASS.
If it FAILS, authoring stops and returns for review (no second
replacement candidate is selected).
