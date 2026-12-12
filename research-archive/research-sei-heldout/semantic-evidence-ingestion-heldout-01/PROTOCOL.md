# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Protocol Draft

```text
status : PACKET_DRAFT (not frozen; awaiting protocol-owner review)
date   : 2026-08-24
```

## Research question

> Can the frozen generic evidence-interface contract losslessly represent
> machine-actionable semantic obligations from NEW independent held-out
> workloads, preserve provenance, and avoid domain-specific ALVA-core
> semantics?

## Inherited (byte-identical from HELDOUT-00, unmodified)

```text
INTERFACE-LOCK.md          04DF7A3590D950D49D45BE0CE9B8FAE619ACEA8A6544280A34B8450E99D1EF77
EXTRACTION-RULES.md        7568D35A36350EE7C3D917233DA78F8B61B24437F781CC2DFDA96684BFC06CC4
REPRESENTABILITY-GATES.md  5043325DDC83AB065B958DF10C2F41559E650398028B0BB8EC69750E5B1DC566

interface_source_sha256: 58A4FF62E60347F58D28481FD847BC1ECD51B05C6EE0D6B5A3C03D8E7D947835
```

These files define the frozen EvidenceRecord schema, the Phase B extraction
discipline (title/body authoritative; comments/repo/tests supporting;
denominator frozen before interface viewing), C1 eligibility
(SOURCE_CONSISTENT + machine_actionable = YES + provenance_sufficient =
YES; zero eligible -> NON-CODEABLE), C2 gates (HELD_OUT_OBLIGATION_PASS,
HELD_OUT_WORKLOAD_PASS all-eligible), packet gates
(GENERIC_INGESTION_SHAPE_REPLICATED >= 4/6 across >= 3 domains and >= 4/6
codeable; INSUFFICIENT_HELD_OUT_EVIDENCE; HOLD_GENERIC_INGESTION_SHAPE_
NOT_REPLICATED), and the failure discipline (no in-packet interface
amendment). They are NOT modified in this packet.

Phase-A acquisition mechanics (TASK_LABEL_MATCH, JUNK predicate,
acceptance filename predicate, pre-T0 base commit rule) are reproduced
verbatim in WORKLOAD-SELECTION.md and byte-pinned to the HELDOUT-00 final
WORKLOAD-SELECTION.md (SHA-256
`14BA04FF387301BCF998AD73387FCC0761C19825353F83D359767744DD8F0C95`,
commit `96d5d34e2410ac2e3877424aa26e356c0cc39432`).

Phase-A independence is operational and mechanical (exact repo+task
identity never used; source repo not in frozen excluded sets; NO semantic
duplicate/variant judgment in Phase A), with a predeclared POST-UNSEAL
INDEPENDENCE AUDIT after Phase B (see WORKLOAD-SELECTION.md).

## Redesigned Phase A (only change vs HELDOUT-00)

```text
fixed prospective source universe (frozen before enumeration)
  -> mechanical acquisition (TOTAL FUNCTION)
  -> ALL eligible candidates retained (NO upper bound)
  -> capture-before-selection
  -> if eligible < 6:                HOLD_INSUFFICIENT_HELD_OUT_POOL
  -> if exactly 6 with >=3 domains and max 2/domain is impossible:
                                     HOLD_DOMAIN_CONSTRAINT_UNSATISFIABLE
  -> otherwise: deterministic source-order selection of exactly 6
```

## Implementation boundary

```text
NO implementation.
NO adapters.
NO checker changes.
NO compiler/core changes.
```

## Stop condition for this revision

Stop for protocol-owner review BEFORE:

```text
- candidate enumeration;
- bundle capture;
- semantic inspection;
- workload selection.
```
