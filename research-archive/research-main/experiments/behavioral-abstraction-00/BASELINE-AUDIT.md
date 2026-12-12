# BEHAVIORAL-ABSTRACTION-00 — Read-Only Language/Compiler Baseline Audit

> Date: 2026-08-23. Audit of `zkidp/alva-core` `alva/` crate at `cd73ae8`
> (v0.14.1-preview.2 line). Read-only; no compiler/language/runtime change.
> Purpose: establish which mechanisms relevant to **reusable caller-supplied
> behavior** already exist before any feature decision.

## Verdict vocabulary

```text
OBSERVED              a fact is present in the audited tree (cite location)
SUPPORTED             mechanism exists and is usable in the language
PARTIALLY_SUPPORTED   mechanism exists in a restricted/dedicated form
NOT_SUPPORTED         no such mechanism in the audited tree
UNKNOWN               could not be determined from the read-only audit
```

## Mechanism table

| # | mechanism | verdict | evidence (file:line) | notes |
|---|---|---|---|---|
| 1 | Type representation (`TypeExpr`) | SUPPORTED (no function type) | `ast.rs:56-61` | `Prim / Named / Vec / Map / Result`; **no function/callable type** |
| 2 | Type kinds (`TypeKind`) | SUPPORTED (no interface/trait) | `ast.rs:65-68` | `Record / Enum / Alias` only; enum variants have **no payloads** |
| 3 | Function/call expressions | SUPPORTED (call by name only) | `ast.rs:147` (`Call(String, Vec<Expr>)`) | callee is a name string; no callable expression |
| 4 | First-class callable/function values | **NOT_SUPPORTED** | `TypeExpr`/`Expr` (full enum `ast.rs:138-230`) | no function-valued expression, no function type |
| 5 | Named function reference as a value | **NOT_SUPPORTED** | `Expr::Ref` (`ast.rs:146`) is a value binding, not a function reference | cannot pass `f` as an argument |
| 6 | Closures / capture | **NOT_SUPPORTED** | no lambda/closure form anywhere in `ast.rs` | `Loop`/`Fold` bind values, not closures |
| 7 | Interface / trait / strategy-like | **NOT_SUPPORTED** | `TypeKind` (`ast.rs:65-68`) | no trait/interface/strategy type |
| 8 | `sort` | SUPPORTED (natural ordering only) | `Expr::Sort` (`ast.rs`), codegen `codegen.rs:892-893` (`__v.sort()`); capability `capability.rs:171` | unary; **no comparator/key argument** |
| 9 | Comparator / key extractor | **NOT_SUPPORTED** | no `sort_by`/`key_by`/comparator form | `sorted -> sort` is only a synonym correction (`capability.rs:45,471`) |
| 10 | `map` / `filter` / `group` | **NOT_SUPPORTED** | `filter` explicitly unsupported (`capability.rs:462-464`); no `map`/`group` builtin | RFC-0003 scope was `contains/any/all/find` only |
| 11 | Element-predicate collection ops | SUPPORTED (dedicated core forms) | `Expr::Any/All/Find` (`ast.rs`), parse `ast.rs:1518-1560`, codegen `codegen.rs:790-831` | `(any elem-var vec pred)` etc.; elem_var bound, predicate inlined |
| 12 | `Fold` (manual accumulation) | SUPPORTED | `Expr::Fold` (`ast.rs:171-179`) | low-level accumulator loop |
| 13 | FFI (`extern` + `rust` template) | SUPPORTED | `ExternDef` (`ast.rs:81-91`), `gen_extern` `codegen.rs:251`; example `examples/store_server.alva:39-60`; effect `unsafe-ffi` (`check.rs:20`) | escape hatch for custom Rust behavior (e.g., comparator) |
| 14 | Record update | SUPPORTED | `Expr::RecordUpdate` (`ast.rs:228-230`), check `check.rs:1509-1618` | RFC-0001 ACCEPTED |
| 15 | Built-in parameterized containers | SUPPORTED | `TypeExpr::Vec/Map/Result` (`ast.rs:59-61`) | built-in; not user-parameterizable |
| 16 | User-defined generics | **NOT_SUPPORTED** | no generic parameters in `TypeDef`/`TypeExpr` | `Alias` is concrete only |
| 17 | Capability registry | SUPPORTED | `capability.rs` BUILTINS/OPERATORS + `alva capabilities describe/list`; AEP `describe_capability`/`list_capabilities` (`aep.rs:301`) | RFC-0008 |
| 18 | RFC-0006..0008 exposure of behavioral abstraction | PARTIALLY_SUPPORTED | AEP construction ops `create_literal/create_call/create_binding/create_if/create_query/...` (`aep.rs:451-559`), operand grounding (RFC-0007), capability catalog (RFC-0008) | exposes construction/grounding/catalog; exposes **no** callable/behavioral form |

## End verdict

```text
READY_TO_DRAFT_PROTOCOL
```

The baseline is unambiguous: **no hidden first-class callable, closure,
strategy, comparator/key, or generic mechanism exists** in the audited tree.
Existing partial mechanisms (Any/All/Find element predicates, `sort` natural
ordering, `Fold`, `extern`-Rust FFI) are precisely documented and can be the
pressure-testing vocabulary for the behavioral-abstraction protocol.

## Boundary

- No language feature is recommended or implemented by this audit.
- `UNKNOWN` was not needed: every mechanism could be resolved to a verdict
  from the audited tree.
