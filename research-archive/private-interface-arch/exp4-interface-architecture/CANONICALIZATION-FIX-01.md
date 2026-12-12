# CANONICALIZATION-FIX-01 (pre-run defect closure)

```text
discovered_by:     zero-model A03 TEXT<->FULL convergence gate
model outcomes:    0 (no model run before, during, or after this fix)
status:            CLOSED - A01-A04 whole-graph semantic hash equality 4/4
```

## Symptom

For A03 (add a new top-level function), the canonical TEXT solution and the
canonical FULL-ALVA solution produced states that were identical at the
function level (same body, params, return type revisions; same hidden
verifier result; same `alva project check` diagnostics) but had different
whole-graph semantic hashes:

```text
TEXT fn node rev 99526537101db9acc3da5a98018ee2fc55b99fb19efe0ea36be07148cb1dfe25
FULL fn node rev 09f738cde80a6a581004545f713cc1b7d0e48101d812c843711c9a890c501bbe
```

## Cause

The text parser (`air.rs fn_to_air`) materializes function nodes with
fields `{name, pure, eff}` and slots `{params, returns, pre, post, inv,
body}`, including an explicit `eff: Names([])` field for pure functions.
The AEP `add_function` handler materialized function nodes with fields
`{name, pure}` only (missing `eff`) and the same slots. Because the
content-addressed revision is `canonical_node(kind, fields, slots)`, the
missing `eff` field produced a different revision for the same logical
function. This is a **construction-path artifact** of new top-level
entities, not a task or representation problem.

## Fix (shared canonical constructor, not an add_function special case)

`air.rs` now exposes one canonical constructor for function nodes:

```text
canonical_function_node(g, entity, name, pure, eff, params, returns,
                        pre, post, inv, body)
```

Canonical policy (documented in the constructor):

```text
fields = { name, pure, eff }
slots  = { params, returns, pre, post, inv, body }
empty contract slots are materialized identically by both paths
NON-empty pre/post/inv are preserved verbatim (never normalized away)
explicit effects are carried in eff with pure kept consistent
```

Both paths now use it:

```text
text parser  fn_to_air              -> canonical_function_node(...)
AEP path     EditSession::add_canonical_function -> canonical_function_node(...)
```

`main.rs add_function` now calls
`EditSession::add_canonical_function(name, true, [], params, returns, [],
[], [], body)`.

## Regression tests (all pass, `cargo test`)

```text
CANO-01 pure function, no contracts        parser == canonical constructor
CANO-02 function with explicit effect      parser == canonical constructor
CANO-03 non-empty pre/post contracts       preserved; parser == constructor
```

Full suite: 28/28 pass (25 pre-existing + 3 CANO).

## Not changed

```text
AST/graph semantics          unchanged
type/effect rules            unchanged
checker behavior             unchanged
codegen/runtime              unchanged
transaction semantics        unchanged
agent-facing operation semantics  unchanged (same 42-tool E3 surface)
task / verifier              unchanged
```

## New Experiment A binary identity (frozen)

```text
alva-core commit:   a2aff35ace5b853b4ba8a7190ffc708833c5faeb (branch
                    exp4/interface-architecture)
Linux binary SHA:   eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23
OCI manifest digest: ghcr.io/zkidp/alva-e3@sha256:d0417b290ffa25694bcdf57cbf18bb3bc74b616b158427b70e4c6e004a3be79f
```

FULL-ALVA is described as: **same E3 agent-facing 42-tool
architecture/surface, with a pre-run canonicalization defect fixed
uniformly for Experiment A** - it is NOT the E3 binary (`512e4e13...`).
Paper 1 / E3 frozen configuration is untouched.

## Re-run result (new binary)

```text
A01 PASS  A02 PASS  A03 PASS  A04 PASS
whole-graph semantic hash equality     4/4
verifier parity (TEXT/FULL both PASS)  4/4
checker diagnostics parity             4/4
wrong variants rejected                8/8
unmodified fixtures rejected           4/4
zero model calls
```

See `tasks/authoring/QUALIFICATION-RECORD.json` and
`tasks/authoring/CONVERGENCE-RECORD.json` for exact hashes.
