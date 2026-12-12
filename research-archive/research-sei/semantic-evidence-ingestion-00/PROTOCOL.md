# SEMANTIC-EVIDENCE-INGESTION-00 — Protocol Draft (no code)

```text
status : HOLD_SEMANTIC_EVIDENCE_INGESTION_00_PROTOCOL_FREEZE_PENDING_HARDENING
packet : PACKET_DRAFT (not frozen; awaiting protocol-owner review)
date   : 2026-08-24
```

## Research question (candidate frozen wording)

> For semantic evidence already coded `machine_actionable = YES`, can we
> define a generic, provenance-preserving evidence-interface contract that
> represents the complete obligation semantics and exposes a checker-facing
> payload without requiring domain-specific core semantics?

## What this packet can and cannot establish

```text
- evaluates DESIGN REPRESENTABILITY only;
- does NOT recode checking_system_visible_pre_T0;
- does NOT demonstrate end-to-end checker visibility.
```

This zero-code packet can at most show that frozen semantic evidence is
losslessly representable and routable to a checker-facing boundary under a
generic contract. It cannot claim `checking_system_visible = YES`, which
requires a real ingestion path.

## Scope

```text
- design/evidence packet only: NO implementation, NO compiler/checker
  change, NO language change;
- discovery examples (NOT confirmatory): W3-1, W3-2, W4-1 — the three
  INGESTION_BLOCKED obligations from SPEC-AVAIL-00;
- promotion decision rule: only after NEW held-out workloads repeatedly
  show the interface absorbs the problem may development begin.
```

## Non-goals

```text
- no domain adapters shipping in the core;
- no check_yaml / check_toml / check_rfc3339 style rules;
- no new language syntax / HOF / generics / refinement types;
- no LLM-based automatic specification inference.
```

## GENERIC CORE criterion (candidate frozen wording)

A candidate evidence interface is core-generic only if the ALVA-side
schema, dispatch logic, and semantic categories contain no
workload/domain-specific concepts.

Forbidden in the generic core/interface:

```text
- yaml / toml / rfc3339 / validateFn / credential-specific fields;
- domain-specific AST or AIR nodes;
- domain-specific checker branches;
- hard-coded domain vocabulary required to interpret the evidence.
```

Allowed:

```text
- target/entity binding;
- provenance;
- source identity;
- generic evidence kind;
- status;
- opaque or adapter-owned payload;
- generic predicate/oracle/reference handle;
- adapter identity/version.
```

Domain semantics may live behind an adapter/library boundary, but may not
be promoted into the ALVA core merely to make a discovery example fit.

## Evidence object sketch (sidecar / IR, core-neutral)

```text
evidence_id
target_entity
provenance
representation
kind:      predicate | invariant | executable_oracle | example |
           external_schema | natural_language
status:    actionable | partial | descriptive_only
source:    file | test | schema | issue | external_spec
adapter_identity
adapter_version
semantic_relation
  (generic predicate/oracle/reference handle ONLY; domain interpretation
   lives behind the adapter boundary, never in core vocabulary)
```

## Per-discovery-obligation coding fields (to be applied to W3-1, W3-2, W4-1)

```text
obligation_id
frozen_semantic_content
minimum_checker_facing_payload
target_binding_required
provenance_required
candidate_evidence_kind
candidate_payload_representation
adapter_responsibility
alva_core_responsibility

generic_interface_representable:  YES | PARTIAL | NO
requires_domain_specific_core_semantics: YES | NO
semantic_loss: NONE | PARTIAL | MATERIAL
provenance_preserved: YES | PARTIAL | NO
unresolved_information: <explicit list>
```

These fields are coded during the zero-code discovery analysis, which is
NOT performed in this revision.

## Discovery terminal gate (candidate frozen wording)

```text
GO_TO_HELD_OUT_INGESTION_PACKET iff:

1. W3-1, W3-2, and W4-1 are all
   generic_interface_representable = YES;

2. all three have
   requires_domain_specific_core_semantics = NO;

3. all three preserve provenance = YES;

4. semantic_loss = NONE for all three;

5. one common interface schema handles all three without adding
   workload-specific schema fields;

6. no obligation semantics are inferred beyond the already-frozen
   SPEC-AVAIL obligation.

Otherwise:

HOLD_NO_GENERIC_INGESTION_SHAPE
```

GO authorizes ONLY the preparation of a new held-out evidence packet. It
does NOT authorize implementation.

## PARTIAL / AMBIGUOUS handling

```text
PARTIAL / AMBIGUOUS / missing preservation is inherited from SPEC-AVAIL-00
as a design constraint and is NOT empirically validated by the three
machine_actionable = YES discovery examples in this packet.
```

## Partial-actionability diagnostic (P0 design requirement)

Semantic coverage view:

```text
concrete examples     present/absent
executable oracle     present/absent
generalized rule      present/absent
external domain rule  present/absent
status: PARTIALLY_ACTIONABLE (when examples are machine-usable but the
        general rule is not fully specified)
```

Goal: an agent knows what semantics are known, machine-actionable, visible,
ambiguous, or still missing BEFORE it edits the program.

## Adapter architecture (P1/P2, library/plugin)

```text
external evidence -> adapters
  (JSON Schema / OpenAPI / test-oracle / contract / schema / domain library)
  -> Semantic Evidence IR -> ALVA core
```

Core provides the generic semantic-relation / evidence interface; concrete
domain knowledge stays in libraries/plugins/adapters.

## Development priorities

| priority | content | core change |
|---|---|---|
| P0 | Semantic Evidence IR + provenance model | keep language semantics unchanged |
| P0 | evidence ingestion API / MCP operations | no |
| P0 | PARTIAL / AMBIGUOUS / missing semantic diagnostics | no |
| P1 | executable-test / schema / contract adapters | no |
| P1 | agent views: obligation / evidence / gap | no |
| P1 | evidence-aware transaction/check workflow | semantic runtime |
| P2 | domain libraries / adapters | library/plugin |
| HOLD | new syntax / HOF / generics / refinement types | — |
| HOLD | large-scale checker relation additions | wait for a new evidence packet showing machine_actionable=YES, visible=YES, relation=NO repeated across independent workloads |

## Non-claim

```text
Even successful generic ingestion does NOT imply checker capability.
A future implemented interface may expose semantics and reveal
current_checker_relation_support = NO as the next bottleneck (W3-1, W3-2,
and W4-1 currently have relation support = NO).
No checker relation is authorized by this packet.
```

## Checker-development gate (future)

Checker relations may be revisited only when a NEW evidence packet shows:

```text
machine_actionable = YES
checking_system_visible = YES
current_checker_relation_support = NO
```

repeated across multiple independent workloads. SPEC-AVAIL-00 shows the
packet is not there yet.

## Stop

Stop for protocol-owner review. Next expected token:
`SEMANTIC_EVIDENCE_INGESTION_00_PROTOCOL_FREEZE_AUTHORIZED`, after which the
zero-code discovery analysis on W3-1 / W3-2 / W4-1 may begin.
