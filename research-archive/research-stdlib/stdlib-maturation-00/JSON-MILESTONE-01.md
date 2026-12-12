# JSON-MILESTONE-01 — Freeze record

> Engineering milestone, implemented 2026-08-24. Branch:
> `zkidp/alva-core @ feat/stdlib-json-v1` (pushed, NOT merged to main).

## Commits

```text
8532939 feat(stdlib): add compiler-managed standard module loading
1de01b7 feat(json): add JSON runtime and alva.std.json std module
b76208c test(stdlib): add end-to-end JSON conformance coverage
```

## Changed files (final tree)

```text
alva/src/ast.rs        Prim::Json variant, parsing, prim_name
alva/src/check.rs      json excluded from hashable map keys; to-string support
alva/src/air.rs        AIR prim name registration (json)
alva/src/codegen.rs    serde_json::Value mapping; 26 glue JSON functions;
                       serde_json dependency in generated crates
alva/src/project.rs    STD_SOURCES registry + inject_std_modules
alva/src/std_src/json.alva   alva.std.json module (compiler-embedded)
tests/stdlib/json/     alva.toml + app.alva + run_test.sh
tests/run_conformance.sh     stdlib suite wiring
.gitignore             tests/**/build/
```

## Public API surface (25 functions)

```text
parse       : string -> result<json, string>
serialize   : json -> string
pretty      : json -> string
get         : json, string -> result<json, string>
index       : json, i64 -> result<json, string>
keys        : json -> result<vec<string>, string>
length      : json -> result<i64, string>
set         : json, string, json -> result<json, string>
is_object / is_array / is_string / is_number / is_bool / is_null
            : json -> bool
as_string / as_i64 / as_f64 / as_bool
            : json -> result<scalar, string>
from_string / from_i64 / from_f64 / from_bool / from_nil
            : scalar -> json
array       : vec<json> -> json
object      : map<string, json> -> json
```

## Verification

```text
JSON tests     16/16 PASS (parse/serialize/pretty, access, predicates,
                         conversions, construction, error paths)
Existing conformance
                typecheck golden PASS
                AIR/AEP suite PASS (air_test 13, construction 112, operand 20,
                canonicalization 15, capability catalog 17, soundness, query)
                manifest hash stability PASS
cargo fmt --check   PASS
cargo clippy -D warnings  PASS
```

## Manifest / AIR / AEP observations

- The std module is an ordinary module: `alva project check` reports
  `2 modules checked` (consumer + injected `alva.std.json`), no user-facing
  alva.toml entry needed.
- The generated interface manifest exposes semantic signatures
  (`parse: result<json, string>`) with stable signature/contract hashes —
  the seed of the planned "package exports machine-readable semantic
  capability metadata".
- `(prim json)` round-trips through AIR via the existing prim name registry.
- JSON functions are pure externs on the compiler's builtin `glue` crate
  prefix; callers declare no capability.

## Open item (blocks main merge)

```text
Prim::Json  vs  generic opaque/foreign nominal stdlib type
— see JSON-TYPE-ARCHITECTURE-QUESTION.md
```
