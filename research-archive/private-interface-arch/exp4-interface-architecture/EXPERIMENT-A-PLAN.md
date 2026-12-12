# Experiment A: interface-architecture tournament (falsification plan)

Status: **draft for freeze; concept accepted (2026-08-28), 5 P0s closed
in this revision; no model runs.** This phase is a head-to-head comparison
of four agent-facing programming interfaces on fresh tasks. It decides,
provisionally, which architecture(s) deserve a formal confirmatory E4 --
it is explicitly a *shortlisting* tournament, not a final architecture
verdict.

## Research question

> For a modern coding agent, which interface architecture deserves the
> next formal, large-scale validation: raw text editing, text editing
> under an ALVA-style semantic verification/control plane, a hybrid with
> optional semantic affordances, or the current full structured-mutation
> interface?

Falsification framing: the current project's core bet is that "structured
mutation should replace source-text editing". Experiment A lets that bet
lose cleanly, but a single 1-run-per-cell pass is only a screen; any
pivot/drop decision requires the confirmatory E4 on the top-2
architectures.

## Asymmetry caveat (pre-registered interpretation rule)

The TEXT arm edits ALVA's own S-expression source projection
(`src/*.alva`), which is NOT a mainstream pretraining language:

- If TEXT >= FULL-ALVA: a **strong falsification** signal for
  "structured mutation must replace text editing" (TEXT wins even on
  unfamiliar source syntax).
- If FULL-ALVA > TEXT: only **medium-strength** support (structured tools
  may help the model bypass unfamiliar `.alva` syntax). In that case a
  mainstream-language Experiment B is required before claiming the
  structured interface is intrinsically better.

## Design

```text
12 fresh tasks x 4 arms x 2 reps = 96 pilot runs (shortlisting screen)
```

Two reps per cell (vs. 1) because E3 showed large between-task
heterogeneity and the evaluated model has run-to-run stochasticity. The
decision table below is framed as architecture
*shortlisting*, not drop/pivot.

Tasks are new (none of t01-t08, FORMAL-72, CONFIRMATORY-01, E3 M01-M12 /
N01-N12) and span a coordination-burden gradient: 4 low / 4 mid / 4 high
(see `tasks/TASK-CARDS.md`). Each task is additionally classified
pre-registered as:

```text
AFFORDANCE-APPLICABLE   a reasonable semantic affordance exists for the
                        task's intent (HYBRID adoption/benefit judged here)
AFFORDANCE-NEUTRAL      no useful semantic affordance; negative control
```

Six tasks are AFFORDANCE-APPLICABLE (A02, A05, A06, A07, A09, A10) and six
AFFORDANCE-NEUTRAL (A01, A03, A04, A08, A11, A12).

Fixed across arms: same task statement, same fixture (the source-text
projection `src/*.alva` + `alva.toml`), same model + provider + reasoning
settings, same container, same host-side hidden verifier, same
coordination metric frozen at authoring time. Only the agent-facing tool
surface changes.

## The four arms (exact tool surfaces in `ARM-DEFINITIONS.json`)

| Arm | Editing path | Verification / ALVA surface |
|---|---|---|
| TEXT | read/write/patch `src/*.alva` | `check_project` = ORDINARY compiler/type/effect diagnostics only (the fair baseline: normal source editing + normal compiler feedback) |
| TEXT+VERIFY | read/write/patch text | TEXT + ALVA semantic control plane: semantic inspect, impact analysis, `resolve_entity`, `preview_semantic_diff`, transactional patch lifecycle (begin/check/commit/discard) |
| HYBRID | text by default | TEXT+VERIFY + optional semantic affordances `migrate_signature`, `rename_entity`, `set_effect` (all existing ALVA operations; agent-selected) |
| FULL-ALVA | structured transactional mutations | the full 42-operation surface - **same E3 agent-facing architecture, with the pre-run canonicalization defect (CANONICALIZATION-FIX-01) fixed uniformly for Experiment A** |

The arm ladder is now clean:

```text
TEXT         = normal source editing + normal compiler feedback
TEXT+VERIFY  = TEXT + ALVA semantic control plane
HYBRID       = TEXT+VERIFY + optional semantic affordances
FULL-ALVA    = structured mutation instead of source editing
```

So TEXT+VERIFY > TEXT can be attributed to the control plane, and HYBRID
is evaluated primarily on AFFORDANCE-APPLICABLE tasks (with
AFFORDANCE-NEUTRAL tasks as negative control), avoiding the
"only-one-affordance" construct mismatch.

## Experiment A binary identity (frozen 2026-08-28)

```text
alva-core commit:    a2aff35ace5b853b4ba8a7190ffc708833c5faeb
Linux binary SHA-256: eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23
OCI manifest digest: ghcr.io/zkidp/alva-e3@sha256:d0417b290ffa25694bcdf57cbf18bb3bc74b616b158427b70e4c6e004a3be79f
```

This is NOT the E3 binary (`512e4e13...`). Paper 1 / E3 frozen
configuration is untouched; FULL-ALVA is the same 42-tool surface on the
Experiment A binary (CANONICALIZATION-FIX-01 applied, CANO-01/02/03 pass).

## Text <-> graph round-trip / golden convergence gate (P0-3)

Before ANY model run, for every task, mechanically verify:

```text
untouched text            --import-->  semantic hash == frozen baseline graph
canonical TEXT solution   --import/check-->  final semantic state S_text
canonical FULL-ALVA solution --check/commit--> final semantic state S_full

S_text == S_full
hidden-verifier result identical on S_text and S_full
check diagnostics identical where applicable
```

Only tasks that pass this gate are eligible. Text tools are
path-allowlisted: they may only read/write the pre-registered source files
(`src/*.alva`); `alva.toml`, verifier files, runner metadata, and any
other workspace content are read-only or absent from the tool surface.

## Metrics (per run; frozen definitions; raw trajectory + telemetry)

```text
correctness               hidden-verifier pass/fail on the final state   [1]
total_prompt_tokens       incl. cache split                              [2]
completion_tokens         incl. reasoning                                [2]
wall_seconds              start -> terminal                              [3]
api_turns                 number of model round-trips                    [4]
failure_repair_burden     failed calls + check-fail -> repair cycles     [5]
first_change_latency      tokens from task start to first successful
                          state change                                   [6]
semantic_adoption         # affordance calls (HYBRID), # inspect/check
                          calls (TEXT+VERIFY), 0 by construction (TEXT)  [7]
raw_tool_call_count       descriptive only, NOT an arm winner metric     [8]
```

Interface-tax / tooling metrics (reported separately; the tax is an
architecture cost, not a confound to remove):

```text
static_tool_schema_tokens    bytes/tokens of the frozen tool schemas in
                             the system prompt
dynamic_conversation_tokens  prompt tokens minus static schema tokens
tool_selection_failures      calls to a tool that is not applicable /
                             unknown operation
argument_binding_failures    malformed / rejected arguments
edit_payload_bytes           patch/write payload size; patch_lines
```

## Coordination moderator (frozen at task authoring)

```text
PRIMARY continuous moderator:  dependent_sites
DESCRIPTIVE secondary:         fan_out, affected_modules
STRATIFICATION ONLY:           LOW / MID / HIGH (for plotting)
```

No post-hoc selection among the three quantities; the primary moderator
is fixed before runs. Final task metadata must contain exact integers
(e.g., `fan_out = 4`, `affected_modules = 3`, `dependent_sites = 5`),
never ranges.

## Decision criteria (architecture SHORTLISTING, not pivot)

The tournament shortlists architectures; a confirmatory E4 on the top-2
architectures (with a fresh preregistration) is required before any
project-level pivot/drop.

| Pattern in the pilot | Shortlisting implication |
|---|---|
| TEXT >= FULL-ALVA on correctness and cost | FULL-ALVA drops out; prioritize text-based arms |
| TEXT+VERIFY best | shortlist TEXT+VERIFY (control-plane route) |
| HYBRID best on APPLICABLE tasks, benefit growing with dependent_sites | shortlist HYBRID (adaptive affordance route) |
| FULL-ALVA clearly best across tasks | shortlist FULL-ALVA; require mainstream-language Experiment B before strong claims |
| all four roughly equal | interface is likely not the main bottleneck; stop expanding this line |

## Purity gates (before any model run)

1. 12 task fixtures + task statements + hidden verifiers authored and
   zero-model qualified (reference passes, wrong variants rejected),
   C1-style; coordination metadata as exact integers.
2. Round-trip / golden convergence gate PASS for all 12 tasks (P0-3).
3. Arm tool surfaces + prompt prefixes frozen (`ARM-DEFINITIONS.json`);
   text tool path allowlist enforced.
4. Model/provider/settings, container, timeout, token cap pinned. Evaluated
   model: OpenAI `gpt-5.6-luna`, Responses API, `reasoning=high`.
5. No outcome-based task, arm, or metric selection; 96 runs; no early
   stopping.

Harness development is firewalled from evaluation: DeepSeek V4-Flash may
assist only with the explicitly authorized E4 protocol and runner/core
source subset. It must not generate evaluated trajectories, task solutions,
gold labels, freeze evidence, or scientific outcomes. No Luna call is allowed
before the 12 x 4 scripted no-model rehearsal and execution freeze pass.

## Cost

E3 averaged ~230k prompt and ~3.9k completion tokens per run. At that
historical envelope, 96 runs imply roughly 20-30M prompt tokens and under
0.4M completion tokens. This is a planning estimate only; the Luna monetary
budget must be computed from the current official price immediately before
the execution freeze. No model call is authorized by this estimate.

## Out of scope for this pilot

- Statistical significance and project-level pivot decisions (E4's job).
- Fine-tuning or tool demonstrations (the zero-shot architecture question
  comes first).
- Mainstream-language text editing (Experiment B, required only if
  FULL-ALVA wins the pilot).
- Changing Paper 1's frozen E3 branch (separate branch, untouched).
