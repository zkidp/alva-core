# SEMANTIC-EVIDENCE-INGESTION-00 — Discovery Analysis: W3-2

```text
obligation_id: W3-2
source       : SPEC-AVAIL-00 phase-b/W3-OBLIGATIONS.md
               (SHA-256 E503B48C51B747C17C1F32966A6ADD601B1C84F6ACA3C28D7B7FDE1BE917308C)
bundle       : phase-a-v2/bundles/C04 (whole-bundle 125E147DA6EF4619FE6718570CA3D090EF67FD0BD65AAAA756868A5746D395A7)
issue        : BurntSushi/toml#451 (base commit 011fa2bc64ce…)
analysis     : ZERO-CODE (design representability only)
```

## frozen_semantic_content

> Redefining a previously implicitly-defined table via a concrete table
> header must remain valid when no direct ancestor is redefined (e.g.,
> `[a.b.c]` followed by `[a]`, as in `valid/implicit-and-explicit-after.toml`);
> the fix for W3-1 must not break this case.

## minimum_checker_facing_payload

A typed predicate payload over parse success + expected key structure:

```text
{
  document,                                 // adapter-owned typed model
  expected_structure: { a.b.c: Hash, a: Hash, a.better: Integer },
  rule_handle: "implicit_to_explicit_table_valid",
  oracle_ref:  toml_test.go metaTests "implicit-and-explicit-after"
}
```

## target_binding_required

YES — binds to the TOML parse/decode entity that must accept the document
and preserve the structure.

## provenance_required

YES — same provenance set as W3-1 (obligation record, bundle, issue
identity, base commit), plus the oracle artifact identity.

## candidate_evidence_kind

`predicate` + `example` (`[a.b.c]` / `[a]` document) +
`executable_oracle` (`toml_test.go` metaTests `implicit-and-explicit-after`,
a frozen pre-T0 test in the bundle asserting the resulting structure).

## candidate_payload_representation

Structured, adapter-owned typed payload (document model + expected
structure + oracle reference), exposed to the ALVA core only as an opaque
`PayloadRef`.

## adapter_responsibility

TOML adapter: parse the document; assert the expected key structure;
maintain the oracle linkage; bind the target entity; expose the typed
predicate result.

## alva_core_responsibility

Same generic routing as W3-1 (target binding, provenance preservation,
dispatch by relation handle, status/kind recording). No TOML vocabulary in
the core.

## generic_interface_representable

YES — under the frozen non-trivial standard; the payload is a typed
adapter-owned predicate/oracle payload routed via the same generic shape,
not a raw untyped blob.

## requires_domain_specific_core_semantics

NO — TOML table semantics remain behind the adapter boundary.

## semantic_loss

NONE — rule, example, and the pre-T0 oracle reference are fully
representable.

## provenance_preserved

YES — obligation record, bundle, issue identity, base commit, and oracle
artifact identity are preserved.

## unresolved_information

```text
- the exact byte-identity of `valid/implicit-and-explicit-after.toml` in
  the external toml-test suite is provenance (not semantics); the frozen
  bundle carries the meta-test that asserts the same structure;
- no semantic content of the frozen obligation is unresolved.
```
