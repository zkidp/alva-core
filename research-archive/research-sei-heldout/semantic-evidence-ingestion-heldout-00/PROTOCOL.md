# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Protocol Draft

```text
status : PACKET_DRAFT (not frozen; awaiting protocol-owner review)
date   : 2026-08-24
```

## Research question

> Can the frozen generic evidence-interface contract losslessly represent
> machine-actionable semantic obligations from NEW independent held-out
> workloads, preserve provenance, and avoid domain-specific ALVA-core
> semantics?

## Confirmatory object

```text
the already-frozen discovery interface:
  COMMON-INTERFACE-SHAPE.md
  SHA-256 58A4FF62E60347F58D28481FD847BC1ECD51B05C6EE0D6B5A3C03D8E7D947835
  (pinned byte-identically in INTERFACE-LOCK.md BEFORE workload selection)
```

## Workload requirements (frozen candidates)

```text
1. 6 NEW independent held-out workloads.
2. >= 3 semantic domains.
3. max 2 workloads per domain.
4. no exact workload previously inspected in any ALVA evidence packet.
5. exclude ALL exact SPEC-AVAIL-00 C01-C11 tasks (v2 pool) and the v1-only
   task identities that appeared in SPEC-AVAIL-00 provenance/selection.
6. W3-1 / W3-2 / W4-1 and their exact source tasks are discovery-only and
   FORBIDDEN as confirmatory evidence.
```

## Phase structure

```text
Phase A  prospective workload selection (frozen source enumeration +
         deterministic selection function; metadata/provenance only;
         frozen domain vocabulary; capture-before-selection; exactly 6
         from an 8-10 pool)
Phase B  obligation extraction (title/body authoritative; comments/repo/
         tests supporting only; denominator frozen BEFORE representability
         coding; frozen interface NOT viewed during extraction)
Phase C1 eligibility coding (machine_actionable YES/PARTIAL/NO;
         provenance_sufficient YES/NO; SOURCE_CONSISTENT; interface unseen)
Phase C2 held-out representability against the frozen interface
Phase D  packet gate (workload PASS replication across domains)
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
