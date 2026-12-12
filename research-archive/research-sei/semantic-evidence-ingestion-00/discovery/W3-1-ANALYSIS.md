# SEMANTIC-EVIDENCE-INGESTION-00 — Discovery Analysis: W3-1

```text
obligation_id: W3-1
source       : SPEC-AVAIL-00 phase-b/W3-OBLIGATIONS.md
               (SHA-256 E503B48C51B747C17C1F32966A6ADD601B1C84F6ACA3C28D7B7FDE1BE917308C)
bundle       : phase-a-v2/bundles/C04 (whole-bundle 125E147DA6EF4619FE6718570CA3D090EF67FD0BD65AAAA756868A5746D395A7)
issue        : BurntSushi/toml#451 (base commit 011fa2bc64ce…)
analysis     : ZERO-CODE (design representability only)
```

## frozen_semantic_content

> A TOML document that first establishes a key implicitly through a child
> (`a.b = "hello"`) and then redefines that key's direct ancestor concretely
> as a non-table value (`a = 7`) must be rejected by the decoder with an
> error (the redefinition must not pass undetected); this holds whether one
> or multiple child keys were defined first.

## minimum_checker_facing_payload

A typed predicate payload over the parsed TOML document key tree:

```text
{
  document_key_tree,                       // adapter-owned typed model
  rule_handle: "key_redefinition_rejected",
  violation_predicate: "exists key K: K established via child key(s) AND
                        K later redefined as a non-table value",
  instance_documents: [a.b="hello";a=7  |  a.b="hello";a.c="hello";a=7]
}
```

## target_binding_required

YES — the evidence binds to the TOML decode entry point / parser entity of
the target program; represented as a generic `EntityRef` on the ALVA side.

## provenance_required

YES — SPEC-AVAIL obligation record hash, bundle whole-bundle hash, issue
identity (repo + number + created_at), base commit.

## candidate_evidence_kind

`predicate` (primary) + `example` (two reproduction documents). No exact
executable oracle exists for this case in the frozen bundle (the adjacent
`error_test.go` duplicate-key case is supporting evidence only).

## candidate_payload_representation

Structured, adapter-owned typed payload (TOML key-tree model + predicate
parameters + instance documents), exposed to the ALVA core only as an opaque
`PayloadRef`.

## adapter_responsibility

TOML adapter: parse the document into the typed key-tree payload; evaluate
the redefinition predicate; bind the target entity; produce the typed
predicate result at the checker-facing boundary.

## alva_core_responsibility

Route the `EvidenceRecord` through the generic schema: bind
`target_entity`, preserve `provenance`/`evidence_id`, dispatch by
`relation_handle` to the adapter, record `status`/`kind`. No TOML
vocabulary enters the core.

## generic_interface_representable

YES — under the frozen non-trivial standard (common contract binds
target/entity, preserves provenance+identity, identifies the adapter,
routes a typed payload through one generic shape, adds no domain
fields/branches). This is not "arbitrary bytes can be stored": the payload
is a typed adapter-owned predicate payload routed via a generic
`relation_handle`.

## requires_domain_specific_core_semantics

NO — TOML semantics remain entirely behind the adapter boundary.

## semantic_loss

NONE — the frozen obligation (rule + two instance documents + provenance)
is fully representable in the payload; nothing is dropped or approximated.

## provenance_preserved

YES — obligation record hash, bundle hash, issue identity, and base commit
are carried in the `ProvenanceRef`.

## unresolved_information

```text
- exact error message/format is not specified by the frozen obligation
  (the obligation requires rejection with an error, not a specific string);
- the general boundary of redefinition shapes beyond the two examples is
  external TOML domain semantics, owned by the adapter, not by the
  interface.
```

Neither item is required for representing the frozen obligation.
