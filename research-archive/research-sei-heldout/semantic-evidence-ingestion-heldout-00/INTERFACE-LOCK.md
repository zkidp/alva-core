# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Interface Lock

```text
status         : LOCKED (byte identity pinned BEFORE workload selection)
source         : semantic-evidence-ingestion-00/discovery/COMMON-INTERFACE-SHAPE.md
source_sha256  : 58A4FF62E60347F58D28481FD847BC1ECD51B05C6EE0D6B5A3C03D8E7D947835
```

## Frozen core-facing schema

```text
EvidenceRecord {
  evidence_id
  target_entity
  provenance
  kind
  status
  source
  adapter_identity
  adapter_version
  relation_handle
  payload
}
```

`payload` is an adapter-owned TYPED payload (via `PayloadRef`), NOT a raw
untyped blob; `relation_handle` is a generic predicate/oracle/reference
handle used for dispatch.

## Non-trivial representability standard (frozen)

`generic_interface_representable = YES` requires a common checker-facing
contract that can:

```text
1. bind evidence to an ALVA target/entity;
2. preserve provenance and evidence identity;
3. identify the adapter/relation responsible for interpretation;
4. route a typed predicate/oracle/reference payload through the same
   generic interface shape;
5. do so without adding workload/domain-specific fields or branches to the
   ALVA-side core interface.
```

A raw untyped blob whose only property is "it can store anything" is NOT
sufficient.

## No-change rules (P0)

```text
EvidenceRecord field may be added        : NO
EvidenceRecord field may be removed      : NO
field semantics may be changed           : NO
generic core branch may be added         : NO
new domain-specific core vocabulary      : NO
```

If a held-out workload requires a new field / semantic change to be
represented, that is a FAILURE of the frozen interface on that workload,
not a reason to amend the interface inside this packet.
