# Core capability audit

Audited canonical Core commit `cd73ae8c653953289ee758ce24e4821f1b4c5108` from implementation and tests, not README claims.

| Capability | Status | Implementation | Test evidence |
|---|---|---|---|
| `stable_entity_identity` | EXISTS | `alva/src/air.rs:68-92,137-184` | `tests/air/handle_canonical_test.py` |
| `caller_dependency_graph` | EXISTS | `alva/src/air.rs:2672-2710` | `tests/air/query_aep_test.py` |
| `semantic_impact_queries` | PARTIAL | `alva/src/main.rs:2240-2255,4700-4880 (experimental/default-off)` | `tests/air/rfc0005_aep_test.py` |
| `structured_replace_operations` | EXISTS | `alva/src/air.rs:3955-4035` | `tests/air/air_test.py` |
| `typed_node_replacement` | EXISTS | `alva/src/air.rs:3955-3983` | `tests/air/air_test.py` |
| `typed_holes` | EXISTS | `alva/src/air.rs:3934-3954,4230-4420` | `tests/air/air_test.py` |
| `bind_symbol` | EXISTS | `alva/src/air.rs:4084-4101` | `tests/air/air_test.py` |
| `rename_symbol` | EXISTS | `alva/src/air.rs:4102-4146` | `tests/air/air_test.py` |
| `transaction_staging` | EXISTS | `alva/src/main.rs:1813-1825` | `tests/mcp/mcp_protocol_test.py` |
| `structural_verification` | EXISTS | `alva/src/construction.rs:24-218` | `tests/air/rfc0006_construction_test.py` |
| `semantic_check_validation` | EXISTS | `alva/src/project.rs:143-188` | `tests/air/air_check_soundness_test.py` |
| `stale_revision_rejection` | EXISTS | `alva/src/main.rs:3686-3745` | `tests/air/rfc0007_operand_test.py` |
| `atomic_commit` | EXISTS | `alva/src/main.rs:2670-2692` | `tests/mcp/mcp_protocol_test.py` |
| `semantic_diff` | EXISTS | `alva/src/main.rs:2661-2669` | `tests/air/rfc0006_construction_test.py` |
| `change_signature_operator` | RESEARCH_ADAPTER_POSSIBLE | `no high-level operator; compose existing identity/caller/hole/replace primitives` | `none` |
| `enum_variant_evolve_operator` | RESEARCH_ADAPTER_POSSIBLE | `no high-level operator; compose construction/match/hole primitives` | `none` |
| `return_type_evolve_operator` | RESEARCH_ADAPTER_POSSIBLE | `no high-level operator; compose impact/hole/replace primitives` | `none` |
| `effect_capability_evolve_operator` | CORE_CHANGE_REQUIRED | `effect checker exists, but no public propagation contract/operator` | `none` |
| `module_interface_evolve_operator` | RESEARCH_ADAPTER_POSSIBLE | `rename and dependency primitives exist; no high-level operation` | `none` |

The existing primitives are sufficient for research-side prototypes of safe rename, signature evolution with typed holes, and enum evolution with explicit exhaustiveness holes. No Core edit is required for this node. A general effect/capability propagation contract would require a separately reviewed Core change.
