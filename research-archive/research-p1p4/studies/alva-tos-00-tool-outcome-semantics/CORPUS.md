# Corpus Inclusion Freeze

## Frozen inclusion rule

A framework is included only if it has inspectable public source or a sufficiently inspectable public interface, is currently usable or historically influential, exposes at least one program- or state-mutating tool, permits source/documentation inspection under its license, and provides enough implementation or protocol material to code result semantics. Closed systems and systems whose outcome contract cannot be traced beyond marketing documentation are excluded.

The audit targets 6–10 frameworks. Selection is not conditioned on whether ambiguity is found. Framework versions, licenses, inspected paths, and documented/implemented/inferred evidence will be filled after source acquisition without changing this rule.

## Frozen selected corpus

1. OpenHands — `All-Hands-AI/OpenHands`
2. mini-SWE-agent — `SWE-agent/mini-swe-agent`
3. SWE-agent — `SWE-agent/SWE-agent`
4. Cline — `cline/cline`
5. Goose — `block/goose`
6. Aider — `Aider-AI/aider`

The selected set intentionally includes terminal-centric, structured-editor, extension/toolkit, and edit-format-mediated designs. A missing tool category is coded `NOT_APPLICABLE`; no substitute framework will be added based on observed results.

## Frozen tool-category sampling rule

For each framework, audit every readily identifiable model-facing category among: file create/write; file edit/replace; patch/apply-diff; shell/command; git/version control; test/check; and special structured mutation. At minimum, audit one mutating path and its result delivery path. Evidence that exists only in documentation is not upgraded to implementation evidence.

## Bound revisions and licenses

| Framework | Commit | License | Inspected subsystem |
|---|---|---|---|
| OpenHands | `82203bb1011cdf0e6eb318a32111806a6f6f734a` | MIT | observation schemas, bash/editor/MCP results |
| mini-SWE-agent | `04d809ceab9df28f9adaed044884180159172930` | MIT | local bash environment |
| SWE-agent | `3ea751c087f32b16e039a2233dd6eefecef325d5` | MIT | bash environment and `str_replace_editor` |
| Cline | `82b8e1fa0471f728e3d9540fd19aa063e2049497` | Apache-2.0 | execute/editor/apply-patch executors and wrappers |
| Goose | `426967db215b923d75f7b94a4a69d82c74a2b0f9` | Apache-2.0 | developer shell, write, and edit tools |
| Aider | `5dc9490bb35f9729ef2c95d00a19ccd30c26339c` | Apache-2.0 | command, SEARCH/REPLACE, lint, and test paths |

No candidate was added or removed after observing results. Exact source links are stored per row in `STATIC-AUDIT.json`.
