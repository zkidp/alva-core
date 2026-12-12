# SEMANTIC-EVIDENCE-INGESTION-00 — Discovery Boundary Erratum

```text
status:
  SEMANTIC_EVIDENCE_INGESTION_00_DISCOVERY_BOUNDARY_ERRATUM

date: 2026-08-24

affected:
  discovery/W4-1-ANALYSIS.md
  discovery/DISCOVERY-DECISION.md
  discovery/DISCOVERY-FREEZE.md
```

## Error

```text
W4-1 minimum_checker_facing_payload used the phrase
"result ... exposes e", which may imply caller-visible accessibility.
Caller-visible accessibility belongs to the separately frozen W4-2
obligation and must not be imported into W4-1.
```

## Authoritative W4-1 semantics

```text
If Validate() returns a non-nil error e, that same error must be
propagated into the validation result produced by Struct(...).
```

## Corrected predicate

```text
if Validate() returns non-nil e,
then Struct(target_struct) produces a validation result whose semantic
error outcome incorporates/propagates that same error e.
```

## Explicit non-requirement

```text
W4-1 imposes NO requirement here about:
- a caller-visible accessor;
- public API exposure of the underlying cause;
- exact ValidationError representation;
- casting/access mechanics.

Those belong to W4-2, which is outside this discovery example.
```

## Gate impact (unchanged)

```text
generic_interface_representable        = YES   unchanged
requires_domain_specific_core_semantics = NO   unchanged
semantic_loss                           = NONE unchanged
provenance_preserved                    = YES  unchanged
```

## Reason

```text
the common EvidenceRecord + adapter-owned typed payload can represent
propagation identity without representing caller-access semantics.
```

## Declarations

```text
original W4-1-ANALYSIS.md / DISCOVERY-DECISION.md / DISCOVERY-FREEZE.md:
  NOT rewritten (kept as history)
implementation/code change : NO
checker/compiler/core change: NO
live GitHub/web/later state: NO
obligation denominator     : unchanged
terminal status            : GO_TO_HELD_OUT_INGESTION_PACKET
                             (pending revised gate audit, see
                              GATE-AUDIT-REVISED.md)
```
