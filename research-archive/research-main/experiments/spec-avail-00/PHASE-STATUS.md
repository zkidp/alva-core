# SPEC-AVAIL-00 — Handoff Status

> Updated 2026-08-23. Read this first to resume work.

## Current state

```text
SPEC_AVAIL_PHASE_B_READY_FOR_REVIEW  (Phase A records, 13aec96)
  -> superseded by
HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE   (bundle-hash erratum, 1705436)
```

## Provenance chain (branch codex/spec-avail-00)

```text
protocol            b494d24
protocol freeze     372e779 (PROTOCOL-FREEZE.md)
checking baseline   cd73ae8
Phase A records     13aec96 (4 files) + 2c01b4d (freeze_record_commit backfill)
Phase A erratum     1705436 (SEALED-BUNDLE-MANIFEST.md + PHASE-A-BUNDLE-HASH-ERRATUM.md)
```

## What is frozen

```text
- 10-candidate neutral pool; selected C01/C03/C04/C06/C08/C10 (6 title-derived
  domains; no semantic inspection; S4 title-only completeness).
- Selected identities pinned by repo + issue + title + created_at + base
  commit + descriptor hash. See phase-a/PHASE-A-FREEZE.md.
```

## The P0 gap and the HOLD

```text
No byte-level capture of the six selected bundles exists locally. R7/S6
require per-bundle content hashes frozen BEFORE obligation extraction.
Re-fetching GitHub issue content now would be a post-hoc repair (forbidden).
=> HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE.
```

## Open decision for the next session

```text
(a) Re-run Phase A with a capture-capable collector: at selection time,
    capture full bundle bytes (issue/task brief snapshot + repo snapshot at
    base commit), compute per-bundle + per-member SHA-256, freeze hashes in
    the Phase-A record; then Phase B unseal verifies hashes first.
(b) Accept the HOLD and close the packet.
```

## Phase B sequence (once unblocked)

```text
unseal W1-W6
-> verify each bundle hash FIRST (else HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE)
-> extract obligations from authoritative semantics only
-> atomic split + dedup + SOURCE_CONFLICT/AMBIGUOUS preservation
-> freeze complete obligation denominator
-> STOP (Phase C not started)
```

## Do not

```text
- rewrite the four original Phase-A files or the frozen protocol files;
- re-fetch GitHub content to fabricate bundle hashes;
- begin obligation extraction or Phase-C coding before the HOLD is lifted.
```
