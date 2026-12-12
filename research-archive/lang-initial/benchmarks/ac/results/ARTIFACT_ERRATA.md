# Artifact errata

This file documents known metadata/artifact issues. Frozen raw data is never
silently rewritten; issues are described here so that any consumer of the
artifact can resolve them reproducibly.

## 1. Per-run `run_validity` label: `isolated_pilot` in formal runs

**Status:** fixed in code for future runs; historical data documented here.

**Issue.** Every per-run `result.json` from the formal experiments carries
`"run_validity": "isolated_pilot"`, while the enclosing summaries
(`formal-summary.json` / `replication-summary.json`) correctly carry
`"run_validity": "formal_isolated"`. The cause is a label bug in
`benchmarks/ac/linux-isolation/host_runner.py`: `run_one()` hard-coded
`"isolated_pilot"` regardless of whether it was driven by the `run` or the
`formal` command.

**Impact.** None on validity: membership in a formal experiment is defined by
the enclosing frozen summary, the task/mode/run cell, the artifact manifest,
and the per-run provenance (image digest, compiler SHA, runner SHA, prompt
SHA), not by this label. All 80 Experiment-1 and 48 Experiment-2 runs were
collected by the unchanged runner (SHA-256 `db89c84a...`).

**Resolution.** `host_runner.py` now accepts a `run_validity` parameter:
`run_one(..., run_validity="formal_isolated")` is used by the `formal`
command, so future formal runs carry the correct per-run label. Frozen
historical result files are intentionally not rewritten.

## 2. Tool inventory count

**Status:** verified; see `benchmarks/ac/AEP_TOOLS.md` (31 tools: 7 read-only,
21 write, 3 transaction). If the count ever drifts from the implementation,
regenerate the inventory from the dispatcher in `alva/src/main.rs`.

## 3. Raw trajectory archive

Raw A/C session transcripts (both experiments plus the t04/t07 case study)
are archived outside the repository; see
`case-study-t07/raw-manifest.json` and the release artifact
`alva-v0.7-paper-artifact.zip` (SHA-256 recorded in
`alva-v0.7-paper-artifact.zip.sha256`).
