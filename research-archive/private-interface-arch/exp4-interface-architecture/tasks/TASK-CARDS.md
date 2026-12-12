# Experiment A task cards (12 fresh pilot tasks)

Status: **draft for freeze.** None of these tasks appear in t01-t08,
FORMAL-72, CONFIRMATORY-01, or E3 (M01-M12 / N01-N12). Coordination
metric values are pre-registered per card; they are re-verified against
the authored fixture before any model run (zero-model qualification step).

Coordination levels: **LOW** (single-local edit), **MID** (multi-call-site
within one module), **HIGH** (cross-module / API evolution /
data-model propagation).

Affordance classification (pre-registered): **AFFORDANCE-APPLICABLE**
tasks have a reasonable semantic affordance for the task intent (HYBRID
adoption/benefit judged here); **AFFORDANCE-NEUTRAL** tasks are the
negative control.

| ID | Level | Affordance class | Semantic affordance |
|---|---|---|---|
| A01 | LOW | NEUTRAL | --- |
| A02 | LOW | APPLICABLE | `set_effect` (effect declaration change) |
| A03 | LOW | NEUTRAL | --- |
| A04 | LOW | NEUTRAL | --- |
| A05 | MID | APPLICABLE | `migrate_signature` |
| A06 | MID | APPLICABLE | `rename_entity` |
| A07 | MID | APPLICABLE | `set_effect` |
| A08 | MID | NEUTRAL | --- |
| A09 | HIGH | APPLICABLE | `rename_entity` |
| A10 | HIGH | APPLICABLE | `migrate_signature` |
| A11 | HIGH | NEUTRAL | --- |
| A12 | HIGH | NEUTRAL | --- |

Coordination metadata rule: final frozen values are **exact integers**
(e.g., `fan_out = 4`, `affected_modules = 3`, `dependent_sites = 5`);
ranges below are draft targets to be replaced at fixture authoring.

---

## LOW

### A01 - single-local literal change
- Class: single-local edit
- Affordance: NEUTRAL
- Statement: "In `run1`, change the argument of the `save` call from `1` to `2`."
- Coordination: fan_out 1, modules 1, dependent_sites 1
- Verifier: the specific call site has the literal `2` (call_arg_literal)
- Wrong variants: wrong literal (3); changed wrong call site

### A02 - effect declaration change (pure -> io)
- Class: single-local edit
- Affordance: **REDEFINED** - see capability note below
- Statement: "Declare `emit` with the `io` effect instead of `pure`."
- Coordination: fan_out 1, modules 1, dependent_sites 1
- Verifier: `emit` has effect io; `run1` stays pure (function_effect)
- Wrong variants: no change; io declared on `run1` instead of `emit`

Capability note (mechanical, 2026-08-28): `rename_entity` does NOT
naturally support parameter entities (`m10.save.param.x` -> entity not
found; `rename_symbol` only rewrites ref/call nodes by bare name; parameter
revisions are not exposed by inspect). Per the review rule, A02 was not
forced into APPLICABLE; the LOW-batch A02 is now an **effect declaration
change, APPLICABLE via `set_effect`**, restoring the 6th
AFFORDANCE-APPLICABLE task. Parameter rename remains a documented
capability gap.

### A03 - add a pure helper and call it once
- Class: single-local edit (greenfield helper)
- Affordance: NEUTRAL
- Statement: "Add a pure function `inc` that returns `x + 1`, and call it
  instead of `(int 1)` at the single call site in `run1`."
- Coordination: fan_out 1, modules 1, dependent_sites 1
- Verifier: `inc` exists with param `x`, returns `x+1`; call site calls `inc`
- Wrong variants: helper exists but call site unchanged; wrong body

Convergence note (2026-08-28): the initial checkpoint exposed a real
pre-run architectural defect for entity-creating tasks (AEP `add_function`
materialized function nodes without the `eff` field the text parser emits).
CANONICALIZATION-FIX-01 introduced a shared canonical function-node
constructor for both paths; with the new Experiment A binary, A03 achieves
whole-graph semantic hash equality (TEXT == FULL), 4/4 tasks converge.

### A04 - change a leaf function's return expression
- Class: single-local edit
- Affordance: NEUTRAL
- Statement: "Change `double` to return `x + x` instead of `x`."
- Coordination: fan_out 1, modules 1, dependent_sites 1
- Verifier: body of `double` is the new expression (structural check)
- Wrong variants: changed the wrong function; incomplete edit

---

## MID

### A05 - add parameter, two callers, one module
- Class: multi-call-site refactor
- Affordance: APPLICABLE (`migrate_signature`)
- Statement: "Add a parameter `scale` of type `i64` to `save` and pass `1`
  at both call sites."
- Coordination: fan_out 2, modules 1, dependent_sites 3 (param + 2 args)
- Verifier: has_param + call_arg_count 2 args at both sites +
  call_arg_literal 1
- Wrong variants: missing one call site; wrong literal

### A06 - rename a function called from three sites
- Class: multi-call-site refactor
- Affordance: APPLICABLE (`rename_entity`)
- Statement: "Rename `save` to `persist` and update all three call sites."
- Coordination: fan_out 3, modules 1, dependent_sites 3
- Verifier: function renamed; no call to `save` remains; all sites call
  `persist`
- Wrong variants: renamed function but missed a call site

### A07 - propagate an effect to two callers
- Class: effect/type constraint change
- Affordance: APPLICABLE (`set_effect`)
- Statement: "Add the `io` effect to `save` and propagate it to the two
  functions that call it."
- Coordination: fan_out 2, modules 1, dependent_sites 3
- Verifier: `save` declares `io`; both callers declare `io`
- Wrong variants: effect added to `save` only; effect on wrong function

### A08 - add a record field, two constructors
- Class: data-model propagation (single module)
- Affordance: NEUTRAL
- Statement: "Add field `flag` (i64) to record `Config` and set it to `1`
  in both constructor sites."
- Coordination: fan_out 2, modules 1, dependent_sites 3
- Verifier: record has field; both constructor sites set it
- Wrong variants: field added, one constructor missed

---

## HIGH

### A09 - cross-module function rename
- Class: cross-module coordinated change
- Affordance: APPLICABLE (`rename_entity`)
- Statement: "Rename the exported function `emit` in module `core` to
  `publish` and update all callers in module `app`."
- Coordination: fan_out = 4, modules = 2, dependent_sites = 4 (exact at freeze)
- Verifier: `core.emit` gone; `core.publish` exists; all `app` call sites
  call `core.publish`
- Wrong variants: renamed definition only; one cross-module caller missed

### A10 - API evolution: add parameter across two modules
- Class: API evolution
- Affordance: APPLICABLE (`migrate_signature`)
- Statement: "Add a parameter `retries` (i64) to the exported `save` in
  module `core` and pass `1` at every caller in modules `app1` and `app2`
  (four call sites)."
- Coordination: fan_out 4, modules 3, dependent_sites 5
- Verifier: has_param + call_arg_count at all four sites + literal 1
- Wrong variants: missed a module; wrong literal; param name mismatch

### A11 - data-model propagation across modules
- Class: data-model propagation
- Affordance: NEUTRAL
- Statement: "Add field `timeout` (i64) to record `Request` in module
  `core`; set it in the constructor and read it in the two consumers in
  module `svc`."
- Coordination: fan_out = 5, modules = 2, dependent_sites = 6 (exact at freeze)
- Verifier: field exists; constructor sets it; both consumers reference it
- Wrong variants: constructor only; one consumer missed

### A12R - cross-module guard/policy propagation (replacement for A12)
- Class: cross-module consistency / policy propagation (high)
- Affordance: NEUTRAL
- Statement: "Change the shared policy predicate from `x >= 1` to
  `x >= 0` in `core.check` and at all four dependent guard sites
  (`guard1`..`guard4`) in modules `app1`/`app2`."
- Coordination: fan_out = 4, modules = 3, dependent_sites = 5 (exact at freeze)
- Verifier: all five predicate sites carry literal `0` (body_literal_values)
- Wrong variants: only core updated (guards not synced); core + app1
  updated (app2 missed)

**Replacement note (2026-08-28, TASK-SUBSTITUTION-AMENDMENT-01)**: the
original A12 (parameter-type change) was not expressible through the
current FULL-ALVA operation surface (parameter type is a slot; no op
mutates slots; parameter revisions not exposed). A12-original is retained
as a capability-gap evidence record and is NOT in the tournament. A12R is
the single frozen replacement: HIGH, NEUTRAL, expressible by existing ops
(probe-gated PASS), and it preserves the 6 APPLICABLE / 6 NEUTRAL balance.

---

## Authoring requirements (next step, zero-model)

For every card:

1. Author the fixture (`src/main.alva` + `alva.toml`) matching the card's
   coordination metric.
2. Author the hidden verifier checkspec (13-predicate verifier family used
   in C1/E3).
3. Author the canonical LOW/TEXT reference solution and 1-2 wrong
   variants; qualify zero-model: reference passes, wrong variants fail,
   no-unrelated-changes gate.
4. Record the coordination metric values in the card from the fixture
   bytes (freeze).
