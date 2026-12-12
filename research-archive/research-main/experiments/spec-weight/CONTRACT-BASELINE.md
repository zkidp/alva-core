# Contract Baseline — `pre` / `post` / `inv` end-to-end audit

> Phase 1 result (2026-08-22). Read-only audit of
> `zkidp/alva-core` `alva/` crate, commit `cd73ae8`
> (v0.14.1-preview.2 line). No compiler files modified.

## Pipeline summary

```text
parse (ast.rs) → AST Function {pre,post,inv} → AIR function node
(air.rs, "contract" child nodes) → checker (check.rs, bool type-check only)
→ codegen (codegen.rs, debug_assert! only) → generated Rust
```

## Where each contract is stored

| question | location |
|---|---|
| `pre` in AST/AIR | `ast.rs:83` (`Function.pre: Vec<Expr>`); parsed `ast.rs:723-724`; AIR function node `air.rs:1475` via `contract_to_air` (`air.rs:1502`) |
| `post` in AST/AIR | `ast.rs:84`; parsed `ast.rs:727-728`; AIR `air.rs:1481` |
| `inv` (function) in AST/AIR | `ast.rs:85`; parsed `ast.rs:731-732`; AIR `air.rs:1486` |
| `inv` (loop) in AST/AIR | parsed `ast.rs:1810-1827`; AIR loop node `air.rs:1201-1208` |
| checker reads it | YES — **type-check only**: `check.rs:447-448` (pre), `450-451` (inv), `455-456` (post, with `result` bound), `1416-1422` (loop inv bool). It never discharges or proves them against the implementation. |
| codegen implementation | `debug_assert!` only: `codegen.rs:195-198` (pre at entry), `202-205` (inv at entry), `223-241` (inv+post at exit with `pctx`), `709-721` (loop inv) |
| release build keeps it | **NO** — `debug_assert!` compiles out when the generated crate is built in release (Rust `debug_assertions=false` default). Alva forwards `--release` to cargo (`main.rs:5123-5124`); no `debug-assertions` override in `Cargo.toml`. |
| contract in semantic hash | **YES** — contract expressions are AIR graph nodes; `semantic_hash()` covers module heads (`air.rs:217-218`); asserted by `tests/manifest/run_test.sh:5` (`same1 vs changed_contract -> 不同（契约变化）`) |
| contract in AIR serialization | **YES** — stored as `"contract"` nodes (`air.rs:1502-1506`), round-trip `contract_air_to_ast` (`air.rs:4932`, wired `air.rs:4902-4910`) |
| diagnostics with contract codes | Partial — `E_CONTRACT_001` ("contract expression must be bool", `check.rs:647-649`). No `E_CONTRACT_*_REFUTED` discharge codes exist. |
| AEP can see contract | **YES (indirect)** — `inspect_entity` returns the full AIR node including `pre`/`post`/`inv` slots (`main.rs:1747-1783`); `create_function` accepts `pre`/`post`/`inv` (`tests/air/air_test.py:165`). No dedicated contract viewer. |

## Runtime enforcement detail

All generated enforcement uses `debug_assert!` with a module/function-qualified
message, e.g.:

```text
debug_assert!({pre}, "[{module}.{fn}] precondition violated");
```

The loop invariant is emitted inline in the accumulator body
(`codegen.rs:709-721`). Because every site is `debug_assert!`, **in release
builds none of the declared contracts are enforced at runtime**.

Documentation matches implementation: `alva/README.md:71` states
“`pre` `post` 契约（编译为 debug_assert）”. **No doc-vs-impl discrepancy
found.** If the language spec is later judged to require release enforcement,
that is a separate `CONTRACT-RUNTIME-HARDENING` concern, explicitly not a
treatment difference for any future experiment.

## The load-bearing gap (hypothesis, not fix)

The checker consumes contracts only to verify they are well-typed bool
expressions. It does **not** compare them against the program's path facts, so
an implementation that contradicts its own declared `pre`/`post`/`inv`
passes `check` today. Whether this is a *recurring, addressable* residual
failure class is the SPEC-WEIGHT-00 question.

## Existing tests touching contracts

```text
tests/contracts/prepost.alva                    build + run (debug) pass
tests/contracts/fail/inv_non_bool.alva          E_CONTRACT_001
tests/typecheck/pass/basic.alva                 pre/post type-check
tests/manifest/changed_contract.alva            interface_hash changes
tests/manifest/run_test.sh:5                    asserts the hash change
tests/air/air_test.py:165,243,380               AEP create_function with contracts
tests/run_conformance.sh:125-131                contracts must build + pass tests
```
