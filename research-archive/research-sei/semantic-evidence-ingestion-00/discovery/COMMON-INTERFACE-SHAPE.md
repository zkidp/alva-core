# SEMANTIC-EVIDENCE-INGESTION-00 — Common Interface Shape

ONE generic schema/interface contract covering W3-1, W3-2, and W4-1. No
separate generic interface is designed per workload.

## Common schema (ALVA-side core contract)

```text
EvidenceRecord {
  evidence_id:      string
  target_entity:    EntityRef          // generic ALVA-side target binding
  provenance:       ProvenanceRef      // source identity, bundle hash,
                                       // obligation id, issue identity
  kind:             predicate | invariant | executable_oracle | example |
                    external_schema | natural_language
  status:           actionable | partial | descriptive_only
  source:           file | test | schema | issue | external_spec
  adapter_identity: string
  adapter_version:  string
  relation_handle:  RelationHandle     // generic predicate/oracle/reference
                                       // handle; the dispatch key
  payload:          PayloadRef         // handle to adapter-owned TYPED payload
}
```

## Non-trivial representability standard (applied)

`generic_interface_representable = YES` requires a common checker-facing
contract that can:

```text
1. bind evidence to an ALVA target/entity (target_entity);
2. preserve provenance and evidence identity (provenance, evidence_id);
3. identify the adapter/relation responsible for interpretation
   (adapter_identity, adapter_version, relation_handle);
4. route a typed predicate/oracle/reference payload through the same
   generic interface shape (kind, status, payload -> adapter boundary);
5. do so without adding workload/domain-specific fields or branches to the
   ALVA-side core interface.
```

An opaque payload is allowed only behind an adapter-owned contract. A raw
untyped blob whose only property is "it can store anything" is NOT
sufficient evidence of representability. The payload here is a typed,
adapter-owned predicate/oracle payload referenced by `PayloadRef` and
interpreted by the adapter identified by `relation_handle`.

## Mapping of the three discovery obligations onto ONE schema

| field | W3-1 | W3-2 | W4-1 |
|---|---|---|---|
| evidence_id | unique record id | unique record id | unique record id |
| target_entity | TOML decode/parse entity | TOML parse entity | struct/field + Struct entry |
| provenance | SPEC-AVAIL W3-1 record + bundle C04 | SPEC-AVAIL W3-2 record + bundle C04 | SPEC-AVAIL W4-1 record + bundle C05 |
| kind | predicate + example | predicate + example + executable_oracle | predicate + example |
| status | actionable | actionable | actionable |
| source | issue | issue + test | issue |
| adapter_identity | toml-adapter | toml-adapter | validator-adapter |
| adapter_version | adapter-owned | adapter-owned | adapter-owned |
| relation_handle | key_redefinition_rejected | implicit_to_explicit_table_valid | method_error_propagated_to_result |
| payload | typed TOML key-tree predicate payload | typed TOML structure/oracle payload | typed validator propagation predicate payload |

No workload/domain-specific field is added to the ALVA-side schema; the
domain vocabulary (TOML keys, validateFn, Struct) lives in the adapter-owned
payloads and relation handles, which the core treats opaquely.
