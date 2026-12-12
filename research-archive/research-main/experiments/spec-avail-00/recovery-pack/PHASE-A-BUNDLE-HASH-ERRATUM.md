# SPEC-AVAIL-00 — Phase A Bundle-Hash Erratum

> Status: **HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE**

## What the frozen rules require

```text
WORKLOAD-SELECTION.md R7: each task's pre-T0 artifact bundle is frozen
(commit + hashes) before obligation extraction begins.
S6: Phase-A freeze records the six final identities AND per-R7 bundle hashes.
```

## What the Phase-A record actually contains

```text
- repo source-tree commit (base commit pin)
- issue/task identity (repo + issue number + title + created_at)
- descriptor_sha256 (neutral identity/provenance descriptor, explicitly NOT
  a semantic-content hash)
```

The actual semantic bytes (issue/task brief snapshot, repo snapshot) were
never captured, so no per-R7 content hash exists.

## Verification performed (2026-08-23)

```text
Searched the local machine for any byte-level capture of the six selected
bundles:
- Downloads (recursive; repo names, issue numbers, capture/sealed/bundle
  patterns)
- Documents/tmp and Documents workspace (recursive)
- user profile (depth-4 directory scan for repo-name dirs)
- descriptor-hash cross-reference (474BE821...)

Result: NO capture artifacts exist. The descriptor hash appears only in the
four Phase-A files themselves. Re-fetching GitHub issue content now to
compute hashes would violate the frozen no-post-hoc-fetch rule.
```

## Unchanged (0-change declaration)

```text
selection changes            : 0
candidate manifest changes   : 0
semantic contents inspected   : 0
obligation extraction begun   : 0
protocol changes              : 0
checker/compiler changes      : 0
gate changes                  : 0
```

## Decision

```text
HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE
```

Per the frozen seal boundary, Phase B may not proceed without a byte-identical
capture of each selected bundle that hash-binds its semantic content. Such a
capture does not exist, and creating one now by re-fetching GitHub content
would be a post-hoc repair, which the protocol forbids.

## Path forward (for a future, properly executed packet)

```text
Phase A must be re-run with a collector that, AT SELECTION TIME and BEFORE
freeze:
1. captures the full task bundle bytes (issue/task brief snapshot + repo
   snapshot at the base commit);
2. computes per-bundle SHA-256 and per-member content hashes;
3. freezes those hashes in the Phase-A record.
Only then can Phase B unseal and verify the bundles against the frozen
hashes before obligation extraction.
```

The four original Phase-A files are NOT rewritten; this erratum and the
sealed-bundle manifest document the provenance gap and the resulting HOLD.
