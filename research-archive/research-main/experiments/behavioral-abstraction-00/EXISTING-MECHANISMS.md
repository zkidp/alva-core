# BEHAVIORAL-ABSTRACTION-00 — Existing Mechanisms Relevant to Caller-Supplied Behavior

> Read-only catalog. Each entry separates **OBSERVED** (fact + location)
> from **INTERPRETATION** (reading; not a feature decision).

## E1. Element-predicate collection ops — `any` / `all` / `find` (RFC-0003)

```text
OBSERVED:
  (any  elem-var vec pred)   Expr::Any   ast.rs, parse ast.rs:1518-1536
  (all  elem-var vec pred)   Expr::All   ast.rs, parse ast.rs:1538-1556
  (find elem-var vec pred)   Expr::Find  ast.rs, parse ast.rs:1558-1578
  codegen inlines a for-loop with the predicate bound to the element
  variable (codegen.rs:790-831); find returns Err(()) when no match.
INTERPRETATION:
  Any/All/Find are dedicated predicate-binding forms. They allow callers to
  supply an inline predicate expression, but do not make that predicate a
  nameable or reusable callable value.
```

## E2. `sort` — natural ordering, no comparator

```text
OBSERVED:
  Expr::Sort(Box<Expr>) unary; codegen `let mut __v = ...; __v.sort(); __v`
  (codegen.rs:892-893); cataloged builtin "sort" (capability.rs:171);
  "sorted" is an authoritative synonym correction to "sort"
  (capability.rs:45, 471).
INTERPRETATION:
  Sorting exists only under the element type's natural ordering. Any custom
  ordering (comparator / key extraction) currently requires an extern Rust
  helper (E4) or a manual sort implementation.
```

## E3. `Fold` — manual accumulation

```text
OBSERVED:
  Expr::Fold(acc_name, init, vec, elem_var, acc_ty, step, ...)
  (ast.rs:171-179).
INTERPRETATION:
  Fold is another dedicated behavior-bearing binder: the caller supplies an
  inline step expression over bound accumulator/element variables. Like
  Any/All/Find, it does not provide a reusable behavioral value.
```

## E4. FFI — `extern` + `rust` template (escape hatch)

```text
OBSERVED:
  ExternDef { name, params, returns, eff, pure, unsafe_ffi, template }
  (ast.rs:81-91); gen_extern (codegen.rs:251); real usage with
  `(extern http.start_server ... (rust "glue::start_server({port})"))`
  (examples/store_server.alva:39-60); effect `unsafe-ffi` (check.rs:20);
  module capability gate `(cap io network unsafe-ffi)`
  (examples/store_server.alva:6).
INTERPRETATION:
  FFI is the existing reusable escape hatch when a behavioral variation
  cannot be expressed through the available dedicated forms or is intended
  to be reused as an operation-level abstraction. Manual in-language
  duplication remains another workaround.
```

## E5. Record update — RFC-0001

```text
OBSERVED:
  Expr::RecordUpdate(type_name, base, fields) (ast.rs:228-230);
  type-checked as partial update (check.rs:1509-1618).
INTERPRETATION:
  Structural updating exists; it is orthogonal to behavioral abstraction
  but appears in the same workloads (state transitions, pipelines).
```

## E6. Capability registry — RFC-0008

```text
OBSERVED:
  compiler-owned BUILTINS/OPERATORS catalog (capability.rs);
  `alva capabilities describe <name>` / `list`; AEP
  `describe_capability` / `list_capabilities` (aep.rs:301, 779-845).
INTERPRETATION:
  The catalog is the compiler's executable single source of truth for
  supported surface forms and can be extended only with a new evidence
  packet under RESEARCH-GOVERNANCE.
```

## E7. AEP construction & grounding — RFC-0006 / RFC-0007

```text
OBSERVED:
  AEP construction ops: create_literal, create_reference, create_call,
  create_binding, create_block, create_if, create_binary, create_query,
  replace_expression, construct_expression (aep.rs:273, 451-592);
  RFC-0007 strict operand grounding (compiler-owned resolution).
INTERPRETATION:
  The control plane can construct and ground any expression the language
  can express; it does not create new language capability. If the language
  has no callable form, AEP cannot construct one.
```

## Summary

```text
Existing caller-supplied behavior in Alva =
  any/all/find element predicates (dedicated inline predicate binders)
  + Fold (dedicated inline accumulation binder)
  + sort (natural order)
  + ordinary named calls
  + manual in-language implementations
  + extern-Rust FFI (reusable escape hatch, unsafe-ffi)

Absent:
  first-class callables, named function references, closures,
  comparator/key extraction, map/filter/group, interfaces/strategies,
  user-defined generics.
```
