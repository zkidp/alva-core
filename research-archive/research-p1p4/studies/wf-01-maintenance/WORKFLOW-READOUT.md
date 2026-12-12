# WF-01 — Config-Aware Build Cache Maintenance

## Outcome

Developmental application maintenance completed, not a P2 formal study or an
independent model benchmark. Core application commit:
`49baab047cc749b3650404fcebc24f2724e3278e`;
parent `ed52e4483921c4a21e19f0a7a0145ed32e6be56f`.
Research starts at `01772871e26c5bf2879727049bdb7eeeceb406c9`.
Both named remote baseline branches still matched those SHAs at preflight.
Separate worktrees were created; no unrelated branch was merged.

`config/<package>` exact UTF-8 bytes (absent = `default`) now participate in
cache/output identity. Successful state uses format 2; legacy/unknown or missing
configuration identity forces rebuild. Live manifests retain dependency
authority. Output/metadata coherence prevents false cache hits after interrupted
promotion, including when configuration is reverted. State directory is fsynced
after metadata rename. No compiler/platform implementation changed.

## Code-understanding check

The pre-edit public contract and impact map are in core
`examples/build_system/WF-01.md`, written before the application patch.
The actual diff covers the record and every constructor, serialization/parser,
cache predicate, config reader, output identity and state merge. One new
application failpoint exposes the output-promoted/metadata-not-published gap.
Unchanged B1–B11 plus external config/crash tests verify behavior, rather than
treating this impact explanation as proof. Independent tuple-based acceptance
also exercises changing dependency membership with source/config combinations.

## Actual tool and authority path

- Current Codex session performed development, source reading, test design and
  review. This was NOT zero-model or independent-human work. No separate API,
  Luna, pilot, formal, or benchmark model sessions were started.
- Read repository ALVA Skill at the exact core baseline, including workflow,
  examples and diagnostic instructions. No ALVA MCP connector was exposed;
  `alva` was not on Windows PATH. No installed ALVA plugin was invoked or updated.
  Repository plugin copies are not evidence of local installation.
- Built that core source with `cargo build --locked` in WSL Ubuntu. Actual CLI:
  `/root/wf01-target/debug/alva`, version `alva 0.14.1-preview.2`, SHA256
  `4d0420313f7018e7b1784e4b0de47b6053bf1694045ea34d78f49183e7295c56`.
  Doctor: compiler/Rust/Cargo OK, optional WASM target absent. Rust/Cargo 1.89.0.
- Used one persistent CLI JSON-lines process: begin transaction, resolve
  `build.model.Package`, applicable operations, inspect attempt, describe
  `add_field`, abort. Executable discovery exposed add_field and transactional
  text operations. No claim that the registry could not express the task.
- Explicitly chose ordinary `apply_patch` source fallback for coordinated
  record/serialization/control-flow changes. All application writes used this
  path. No semantic mutation or commit was performed. Source authority remained
  in place: `alva-air/current` absent before and after; no stale AIR/source mix.
- ALVA project check, native code generation/build and generated unit tests
  exercised the finished program. Python subprocess acceptance drove the real
  executable through filesystem inputs and durable output/report observations.

## Acceptance and ordinary development failures

- Original baseline: B1–B11 PASS; generated application tests 2/2 PASS.
- Final clean output-directory build: project check/build PASS, generated tests
  2/2 PASS; original B1–B11 PASS (test bytes unchanged).
- Config acceptance: C1–C12 PASS, including a real legacy binary's persisted
  state, exact-byte/default semantics, reverse closure, restart, unsupported
  metadata, I/O failure and both crash boundaries.
- Independent behavioral oracle in `acceptance.py`: 50 fresh process builds,
  250 package decisions PASS. It derives nested public input tuples, imports no
  application/test code, and does not reproduce the output hash algorithm.
  This is implementation independence, not independent authorship or a held-out
  benchmark. It was written by the same Codex development session.
- Negative control: config suite on baseline fails C2 because old code caches
  all nodes after a configuration change, as expected.
- Core regression: `cargo clippy --locked -- -D warnings` PASS;
  `cargo test --locked` 43/43 PASS on Linux. `cargo fmt --check` unavailable:
  rustfmt is not installed in the WSL toolchain. No Rust files changed.
- Windows native initial build failed: missing MSVC `link.exe`; no platform
  fix applied. First temporary Linux build was not available at a later `/tmp`
  lookup, so verification used a persistent `/root` target directory instead.
- Discovery `inspect_function` used `function` instead of required `name` and
  was rejected; transaction subsequently aborted, no mutation.
- Independent acceptance initially rejected a blank report line in its parser;
  blank-line filtering repaired the harness, not the expected cache behavior.
- Baseline and final generated Rust emit redundant-semicolon warnings. These
  are disclosed, not suppressed. No failing application behavior remains in
  the tested Linux environment; Windows runtime execution was not validated.

Final accepted buildsys SHA256:
`a0ec315f03fb440b9347b1a5392ccbb2f8852ccc2f96d01237a1a84ce1dd37cf`.

## Replay

With `CORE` pointing to the application commit checkout and `ALVA` to a CLI
built from the stated core source (Linux Rust/Cargo available):

```bash
"$ALVA" project check "$CORE/examples/build_system/alva.toml" --json
"$ALVA" project build "$CORE/examples/build_system/alva.toml" --test --out-dir "$OUT"
python3 "$CORE/examples/build_system/tests/build_cases.py" --exe "$OUT/buildsys/target/debug/buildsys" --root "$CASE_ROOT"
python3 "$CORE/examples/build_system/tests/config_cases.py" --exe "$OUT/buildsys/target/debug/buildsys" --legacy-exe "$BASELINE_EXE"
python3 acceptance.py --exe "$OUT/buildsys/target/debug/buildsys"
```

Use a dedicated disposable `CASE_ROOT` (the original B suite resets it).
`BASELINE_EXE` is built from the unchanged pre-WF-01 example at the parent commit.
Native outputs remain outside the repositories.

## Workflow decision

ALVA checking/building provided a concrete executable acceptance path without
writing Rust glue or changing the platform. Semantic discovery located the
record and advertised operations, but no measured editing-time reduction can be
attributed to it: ordinary source navigation and patches did the actual edit.
Persistent JSON-lines setup, API argument discovery, and local linker setup
added overhead. The repository Skill made the authority boundary explicit;
this was useful even though source fallback did the construction.

A small same-language workflow comparison is worth designing only if it
distinguishes semantic edits, transactional text edits and ordinary text edits,
and records setup cost separately. WF-01 alone does not establish superiority
or authorize such a comparison. No P2-04, release, language migration or new
experiment was started. Historical 04/P2 evidence and private papers untouched.
