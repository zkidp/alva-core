# SEMANTIC-EVIDENCE-INGESTION-00 — Discovery Analysis: W4-1

```text
obligation_id: W4-1
source       : SPEC-AVAIL-00 phase-b/W4-OBLIGATIONS.md
               (SHA-256 0DD9CE73BC9EAF1359974094BAE205DC9FC25A20FCE2DB85D8DB738989DFFD40)
bundle       : phase-a-v2/bundles/C05 (whole-bundle 2314B8BBBE847438D65990B74FDA541569F6C1969A02E1DCEB742F97CD12478F)
issue        : go-playground/validator#1575 (base commit 7c334e52092a…)
analysis     : ZERO-CODE (design representability only)
```

## frozen_semantic_content

> When a struct field uses the `validateFn` tag and the struct implements
> `Validate() error`, the error returned by that method must be propagated
> into the validation result returned by `Struct(...)`.

## minimum_checker_facing_payload

A typed predicate payload over the validation result:

```text
{
  target_struct, field, tag: "validateFn", method: "Validate() error",
  rule_handle: "method_error_propagated_to_result",
  predicate: "if Validate() returns non-nil e, then Struct(target_struct)
              result is non-nil and exposes e",
  instance:   (Go reproduction from the frozen issue body)
}
```

## target_binding_required

YES — binds to the struct/field entity (and the `Struct` validation entry)
in the target program.

## provenance_required

YES — obligation record hash, bundle whole-bundle hash, issue identity,
base commit.

## candidate_evidence_kind

`predicate` (primary) + `example` (Go reproduction). No pre-T0 test encodes
the propagation obligation (the frozen `TestValidateFn` asserts only the
generic tag failure, i.e., evidence of absence).

## candidate_payload_representation

Structured, adapter-owned typed payload (target struct/field, tag, method,
predicate parameters, instance), exposed to the ALVA core only as an opaque
`PayloadRef`.

## adapter_responsibility

Validator adapter: map Go struct/`validateFn` semantics onto the typed
payload; evaluate the propagation predicate against a validation result;
bind the target entity.

## alva_core_responsibility

Same generic routing as W3-1/W3-2. No validator vocabulary enters the core.

## generic_interface_representable

YES — under the frozen non-trivial standard; typed adapter-owned predicate
payload routed via the same generic shape, not a raw untyped blob.

## requires_domain_specific_core_semantics

NO — validator/`validateFn` semantics remain behind the adapter boundary.

## semantic_loss

NONE — the frozen obligation (rule + reproduction + provenance) is fully
representable.

## provenance_preserved

YES — obligation record, bundle, issue identity, and base commit are
preserved.

## unresolved_information

```text
- the exact accessor/API through which the cause must be exposed is not
  specified by W4-1's frozen statement (that detail belongs to W4-2); W4-1
  requires propagation into the result, which is fully representable;
- the concrete result-type shape of the target library is not specified,
  which is adapter-owned domain knowledge, not interface semantics.
```
