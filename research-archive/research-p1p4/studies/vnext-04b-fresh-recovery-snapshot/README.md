# VNext-04B fresh M / M+Csnap freeze

Status: **zero-model qualification and boundary freeze completed**; model
execution NOT_STARTED. This study tests optional historical snapshot information,
not live RecoveryContext maintenance or the complete 02B lifecycle.

48 tasks, 96 matched cases (80 stale + 16 serial controls), 192 planned episodes.
The canonical Minimal Iterative Recovery loop and core are unchanged. See
[protocol.md](protocol.md) for arms, actual surfaces, budgets and interpretation.

## Package layout

- `harness.py`: native construction helpers and immutable snapshot reader.
- `session.py`: local host adapter; no provider client or model calls.
- `qualify.py`: native boundary construction and deterministic witnesses.
- `analysis/evaluator.py`: independent host-side structural/behavioral checker.
- `analysis/validate_package.py`: paired input checks, actual host replays and
  native codegen/Rust behavioral validation.
- `analysis/supplementary_checks.py`: signature facts, budget checks and retained
  compiler caveat.
- `analysis/seal.py`: additive manifests and private archive sealing.
- `analysis/verify_freeze.py`: read-only checksum and population verification.
- `freeze/`: generation, boundary/snapshot, schedule, complete private inventory,
  and top-level freeze manifests.
- `results/`: qualification counts and validation/caveats (no model outcomes).

## Public/private boundary

Repository AGENTS.md forbids held-out material and raw sessions in Git. Therefore
the pushed freeze package includes executable harness/evaluator, protocol,
per-file SHA256 inventory and aggregate manifests, **not raw private tasks,
reference states, hidden requirement examples, or native histories**. Those are
physically sealed in the local private archive identified by FREEZE.json. The
archive is required for full private replay; a public checkout alone can verify
the public seal but cannot run a held-out task. This is an access limitation,
not a claim that inputs are missing or placeholders.

The private package contains source P0, actual native AIR generations, both
writer proposals/transcripts, real rejection, snapshots, full initial request
JSON, reference/wrong variants, private requirements, schedule, budgets, native
tool descriptions, Rust receipts and host verification. It also contains the
operative generator/spec plus a clearly non-operative draft syntax artifact.

## Commands

Use Python 3 (qualification used 3.14) and the exact pinned core/binary. Paths are
CLI arguments, not embedded dataset dependencies. No credential file is needed.

```text
python -B -m unittest discover -s studies/vnext-04b-fresh-recovery-snapshot -p test_snapshot.py
python -B studies/vnext-04b-fresh-recovery-snapshot/analysis/verify_freeze.py --private PRIVATE/freeze-run --archive PRIVATE/VNEXT-04B-PRIVATE-FREEZE.zip
```

The generation/qualification commands are recorded for reconstruction, but
**must not be rerun over the frozen directory**. Exclusive file creation rejects
overwrites. Replays use fresh scratch locations and externally frozen hashes.
Full deterministic reconstruction is a separate audit, not permission to replace
the frozen task universe or refresh snapshots.

No change to V2 evidence, previous developmental results, manuscript, core or
installed plugins. Batch patch DEFERRED. No confirmatory study or release rollout.
