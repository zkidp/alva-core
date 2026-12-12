# Contract Provenance Reconciliation — `f54155f` vs `cd73ae8`

> Phase 1.5-A result (2026-08-22). Mechanical comparison of every
> contract-pipeline file between the frozen language-evidence baseline
> (`f54155f`, RFC-0008 / v0.14.1-rfc0008) and the audited tree
> (`cd73ae8`, v0.14.1-preview.2 line).

## Verdict

```text
CONTRACT_SEMANTICS_EQUIVALENT
```

The `CONTRACT-BASELINE.md` audit performed at `cd73ae8` describes the same
`pre`/`post`/`inv` semantics as the frozen baseline `f54155f`. No re-audit at
`f54155f` is required.

## Diff audit (`git diff --stat f54155f..cd73ae8`)

Changed files relevant to the contract pipeline:

| file | change | contract-semantic impact |
|---|---|---|
| `alva/Cargo.toml` | version `0.1.0` → `0.14.1-preview.2`; added `serde`/`serde_json` deps | none (build metadata only) |
| `alva/src/air.rs` | `EditSession::set_field`: re-validates node, computes the new revision, and errors if the staged revision was not materialized (`air.rs:4158-4177`) | none — edit-session bookkeeping; contract nodes are still stored and content-hashed identically |
| `alva/src/main.rs` | added `--version`, `mcp` command, `doctor` command, `describe_json` uses `a.schema.shape()`, usage text | none — CLI/ops additions; no change to `check`/`build`/`manifest` contract handling |
| `tests/air/query_aep_test.py` | comment text; keeps RFC-0002 A1 default-off assertion | none |
| `tests/air/run_air_test.sh` | skips `agent_tools_test` when `benchmarks/ac` fixtures absent | none (fixture availability only) |

Contract-pipeline files with **zero diff** across `f54155f..cd73ae8`:

```text
alva/src/ast.rs          (parse + Function {pre,post,inv})
alva/src/check.rs        (contract bool type-check)
alva/src/codegen.rs      (debug_assert! emission)
alva/src/manifest.rs     (interface_hash computation)
alva/src/construction.rs (AEP construction incl. contract slots)
alva/src/diag.rs
alva/src/s_expr.rs
alva/src/project.rs
tests/contracts/
tests/manifest/
tests/typecheck/
tests/codegen/
```

## Interpretation

- Parser/AST representation of `pre`/`post`/`inv`: identical.
- AIR storage, serialization, and content addressing of contracts:
  identical (the `air.rs` change is `set_field` staging mechanics, not node
  schema/hash semantics).
- Checker behavior toward contracts: identical (bool type-check only, no
  discharge).
- Codegen runtime enforcement: identical (`debug_assert!` only).
- Manifest/semantic hashing: identical (contract change still flips
  `interface_hash`, as asserted by `tests/manifest/run_test.sh`).
- CLI build/release behavior: identical for `check`/`build`/`manifest`.

## Residual note

The frozen experiment binaries are static builds of `f54155f`
(treatment `alva-v0.14.1-rfc0008`) and `97c88fd` (control
`alva-v0.9-rfc0005-aep`). The equivalence verdict covers contract semantics
only; MCP/`doctor`/installer additions present at `cd73ae8` are irrelevant to
the audit.
