# Experiment A harness changes

Current runner (`alva-core/tests/e3/runner/`) supports: host/container
transport, deepseek/scripted relay, per-arm tool schemas
(`TOOLS-LOW.json` / `TOOLS-HIGH.json`), arm-blind host verifier on the
committed ALVA store, raw trajectory + telemetry + provenance. It has no
text-editing tools and no text-verification path.

## Required additions

### 1. Text tool surface (all non-FULL-ALVA arms)
New relay-side tools operating on the workspace fixture files:

```text
read_file(path)            -> file contents
list_files(path)           -> workspace file tree
write_file(path, content)  -> full overwrite (validated UTF-8)
apply_patch(diff)          -> unified diff applied to the workspace;
                              rejected cleanly on conflict (ok=false)
```

### 2. Text transactional lifecycle (TEXT+VERIFY, HYBRID)

```text
begin_patch_session()  -> snapshot of workspace files
check_project()        -> re-import src/*.alva into ALVA, run the semantic
                          checker (types/effects/contracts); returns
                          diagnostics (ok=true only if clean)
commit_patch()         -> finalize current text state (harness marker)
discard_patch()        -> restore the begin-session snapshot
```

`check_project` semantics: in the TEXT arm it returns ORDINARY
compiler/type/effect diagnostics only (fair baseline = normal source
editing + normal compiler feedback). TEXT+VERIFY / HYBRID expose the same
check plus the semantic control plane (inspect/impact/resolve/
preview/discard); the arm difference is the tool set, not a stronger
check.

### 2b. Text tool path allowlist
Text tools may only read/write the pre-registered source files
(`src/*.alva`). `alva.toml`, verifier files, runner metadata and other
workspace content are not writable and are hidden from listing. Enforced
in the tool implementations and verified by a harness gate before any
model run.

### 3. Arm configurations
Four frozen schema sets + prompt prefixes (in `ARM-DEFINITIONS.json`):
TEXT, TEXT+VERIFY, HYBRID, FULL-ALVA (42-tool E3 HIGH surface unchanged).

### 4. Text verification path (correctness metric)
For TEXT / TEXT+VERIFY / HYBRID, after termination the harness:

```text
workspace src/*.alva  --import-->  ALVA graph  --check-->  hidden verifier
```

The S-expression projection is ALVA's import/export form, so the verifier
and checkspec are IDENTICAL to FULL-ALVA; only the mutation path differs.

### 5. Same-input design
All arms receive the same fixture bytes (including the `src/*.alva` text).
FULL-ALVA treats the graph as authoritative (text files are inert);
text arms edit the text and the harness re-imports. This keeps the
representation, checker, task, and verifier fixed across arms.

### 5b. Round-trip / golden convergence gate (before any model run)
For every task, mechanically verify before the tournament:

```text
untouched text            --import-->  semantic hash == frozen baseline graph
canonical TEXT solution   --import/check-->  final semantic state S_text
canonical FULL-ALVA solution --check/commit--> final semantic state S_full
S_text == S_full
hidden-verifier result identical on S_text and S_full
check diagnostics identical where applicable
```

Only tasks passing this gate are eligible (`round_trip_gate` in
ARM-DEFINITIONS.json).

### 6. Metric derivation (new frozen script, before any run)
Experiment A is NOT scored with the E3 churn classifier (its window is
mutation-based). A new metric script derives, from the raw trajectory +
telemetry:

```text
correctness, total_prompt_tokens, completion_tokens, wall, api_turns,
failure_repair_burden, first_change_latency, semantic_adoption,
raw_tool_call_count (descriptive only)
```

Definitions frozen in the script before runs (see EXPERIMENT-A-PLAN.md).

### 6b. Interface-tax metrics
Reported separately (the tax is an architecture cost, not a confound):

```text
static_tool_schema_tokens    frozen tool schemas' token cost in the system
                             prompt (computed once per arm)
dynamic_conversation_tokens  prompt_tokens - static_tool_schema_tokens
tool_selection_failures      unknown/inapplicable tool calls
argument_binding_failures    malformed/rejected arguments
edit_payload_bytes / patch_lines
```

## Where the code lands

On an `alva-core` sibling worktree/branch, keeping all E3 bytes untouched:

```text
tests/e4/runner/
  text_workspace.py       read/list/write/apply_patch + snapshot lifecycle
  arm_runtime.py          text/AIR synchronization and arm dispatcher
  semantic_session.py     internal E3 AEP transaction adapter
  luna_relay.py           pinned Responses API function loop
  tool-schemas/           generated four-arm schemas + hash manifest
  formal_runner.py        E4-only arm runner (never modifies E3 runner)
  rehearsal_runner.py     12 x 4 deterministic no-model rehearsal
```

This branch is NOT part of Paper 1's frozen E3 configuration and does not
change the E3 prereg hash.
