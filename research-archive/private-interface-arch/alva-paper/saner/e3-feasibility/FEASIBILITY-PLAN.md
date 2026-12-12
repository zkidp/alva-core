# E3 granularity feasibility -- plan (zero-model)

Status: **scaffold opened 2026-08-26 on branch `exp3/granularity-feasibility`**
from Paper 1 hardening baseline `8d2f4c6`.

## Scope

Only zero-model feasibility for Experiment 3 (operation granularity). No
formal model runs, no task authoring, no preregistration freeze. The purpose
is to prove or disprove, before 2026-09-06, that a HIGH arm can be built as
**the same binary, same semantics, same primitives, one deterministic
compound operation** with no new program semantics and no privileged
information.

## A. Code purity + information purity

1. HIGH operation implementable as a pure control-plane compound of LOW
   primitives (handler composes existing `EditSession` APIs only).
2. Mechanical audit: `git diff --exit-code` empty on forbidden paths
   (`ast.rs`, `check.rs`, `codegen.rs`, `s_expr.rs`, `diag.rs`,
   `manifest.rs`, `project.rs`, `air.rs` semantic core).
3. Allowed difference: gated registry entry + compound handler + tool docs.
4. SEMANTIC CAPABILITY PARITY: every piece of information or action HIGH
   uses must be expressible through the frozen LOW public primitive surface
   (no private compiler tables, no task-specific heuristics).

## B. Same-binary design

1. Feature-gate mechanism already exists (`OperationSpec.gate` +
   `gate_enabled(env)`); verify it can hide/show the compound operation
   from the same executable.
2. Two tool-surface checks (`scripts/tool_surface_diff.py`):
   - SOURCE REGISTRY: static `aep.rs` registry diff between baseline and
     feasibility head is exactly +1 gated spec, nothing removed.
   - RUNTIME EXPOSED SURFACE: one binary, gate OFF -> 41 public operations,
     gate ON -> 42, added exactly `migrate_signature` (Rust test).
3. The compound operation must NOT auto-commit: agent still calls the same
   `check` and `commit` in both arms.

## C. Not started (explicitly deferred)

- Fresh task authoring and hidden verifier writing: **after** A/B pass the
  gate. Only inclusion criteria are maintained
  (`INCLUSION-CRITERIA.md`).
- Preregistration freeze: **not yet**.
- Any model run: **not authorized**.

## Evidence pack

See `EVIDENCE-PACK.md`; run the scripts in `scripts/` and fill the
declaration templates as the checks complete.
