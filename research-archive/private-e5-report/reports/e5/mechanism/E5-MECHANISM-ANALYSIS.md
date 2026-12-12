# E5 Mechanism Analysis (B1–B4)

**Label:** `EXPLORATORY / POST-CONFIRMATORY MECHANISM ANALYSIS`

**Record:** `E5_MECHANISM_ANALYSIS_01`

**Source:** frozen 1104-session evidence (`E5-FORMAL-RESULT-INDEX.json`, SHA prefix `8d65809d`), per-session evidence directories, and static candidate fixture/reference trees at `exp5-selective-semantic-leverage/candidates/`.

**Scope statement.** This document is a descriptive, post-confirmatory mechanism analysis. It performs no model calls, no new confirmatory test, and no modification of frozen experiment artifacts. It does not alter, reinterpret, or re-litigate the preregistered H1 / BREADTH / NEUTRAL gates, all of which remain exactly as recorded in the confirmatory analysis (H1 FAIL, BREADTH FAIL, E6 FAIL; neutral safety PASS). All numbers below are observational.

**Companion files (same directory):**

- `SET-EFFECT-TAXONOMY.csv` (B1, 120 set_effect HYBRID sessions)
- `MIGRATE-SIGNATURE-TASK-COMPARISON.csv` (B2, 40 migrate_signature tasks)
- `RENAME-CEILING-ANALYSIS.csv` (B3, 40 rename_entity tasks)
- `INTERACTION-MECHANISMS.csv` (B4, family × arm × metrics)
- `MECHANISM-SUMMARY.json` (machine-readable rollup)

---

## 0. Method and metric definitions

All session metrics are derived mechanically from the frozen per-session evidence files:

- `disposition.json` — status, API-turn count, tool-call count, semantic-tool call count;
- `verifier.json` — returncode and parsed obligation predicates;
- `transcript.json` — per-tool rows with `api_turn`, `status`, and arguments;
- `tool-adoption.json` — successful semantic-tool applications with arguments;
- `usage-aggregate.json` / `usage-per-turn.json` — token totals and reasoning-token counts.

Definitions used in this analysis:

- **Adoption (ok)** — at least one semantic tool row (`set_effect` / `rename_entity` / `migrate_signature`) with `status == "ok"` in a HYBRID session.
- **Attempt** — at least one semantic tool row regardless of `status` (rejected calls count as attempts).
- **TEXT arm** has no semantic mutation tools; **TV arm** has no semantic mutation affordance by design. Adoption columns are therefore 0 for those arms.
- Static task properties are **textual approximations** computed from the fixture vs. text-reference diff of the task module (non-`app` `.alva` file). They are not ALVA semantic analyses.
- Cross-module call radius is constant/zero in this pool: every E5 fixture has exactly one non-`app` task module, so cross-module propagation depth cannot vary.

Metrics that are not present in the frozen evidence schema are marked **unavailable**, not estimated: per-call latency/wall-clock time, model reasoning text, and tool-level duration are unavailable. Reasoning-token counts are available from `usage-per-turn.json`.

---

## 1. B1 — set_effect HYBRID taxonomy (120 sessions)

Session-level summary matches the accepted confirmatory evidence exactly: **47/120 PASS**, 81 adopted (45 PASS, 36 FAIL), 39 not adopted (2 PASS, 37 FAIL).

| Group | Sessions | PASS | FAIL |
| --- | ---: | ---: | ---: |
| Adopted (semantic tool ok) | 81 | 45 (55.6%) | 36 |
| Not adopted | 39 | 2 (5.1%) | 37 |
| **Total** | **120** | **47** | **73** |

Adoption is therefore strongly associated with success (55.6% vs 5.1%), but the association is descriptive: adoption timing is late, and unadopted successes (2/39) show the task is achievable by raw text editing.

### 1.1 Taxonomy classes

Class precedence: `D/E_unobserved` (no ok adoption) → `F` (adopted but FAIL) → `C_late` (adopted, PASS, first ok adoption after the midpoint of API turns) → `B_repair` (adopted, PASS, early/on-time, with post-adoption `write_file` or explicit `project build`) → `A_clean` (adopted, PASS, early, no post-adoption repair).

| Class | Count | Meaning |
| --- | ---: | --- |
| `A_clean` | 0 | Early clean adoption, no post-adoption write/build |
| `B_repair` | 6 | Early/on-time adoption, then a post-adoption write or explicit build |
| `C_late` | 39 | PASS with adoption only after the midpoint of the session |
| `F` | 36 | Adopted but verifier FAIL |
| `D/E_unobserved` | 39 | Never successfully adopted (D: knew but declined vs. E: did not recognize are **not separable** from tool logs) |

Every one of the 45 adopted-PASS sessions either adopted late (`C_late`, 39) or performed post-adoption repair/verification work (`B_repair`, 6). No session achieved a clean early adoption followed directly by PASS. The earliest successful adoption across all 120 sessions is at API turn 11; the median first-ok-adoption turn among adopters is **15** (median total turns 21), i.e., adoptions cluster in the second half of the session after substantial exploration.

### 1.2 Failure modes of adopted-but-FAIL sessions (36)

| Failure mode | Count |
| --- | ---: |
| Failing obligation OBL-002 only (constructor/state-entry obligation in the frozen verifier predicates) | 34 |
| No verifier predicate signal (verifier-level failure; C001 HYBRID R2/R3) | 2 |
| Failing obligation OBL-001 only | 0 |
| Failing obligation OBL-003 only | 0 |
| Multiple obligations | 0 |

When the model adopted the semantic tool and still failed, the dominant pattern is: the target effect predicate (OBL-001) passes, but the OBL-002 (constructor/state-entry) predicate fails. This reproduces, at scale, the `P/F/P` pattern that the mixed set_effect strata were designed to test. Two adopted-but-failing sessions (C001) have no parsed predicate signal; they are verifier-level failures, not obligation classifications.

### 1.3 Target accuracy and tool status

- All 81 adopted sessions invoked the **correct target function** (`adopted_target_matches == 1`; 0 off-target calls, 0 unknown).
- set_effect calls: 81 `ok`, **0 rejected**.
- No malformed calls recorded anywhere in the 1104 sessions.

### 1.4 Pre/post adoption behavior

Adopters typically explored first (median pre-adoption non-semantic tool uses: 15 tool rows before the first ok adoption) and usually ran a project check or build after adoption (`post_semantic_checks`/`post_semantic_builds` are common even in PASS rows). Because the frozen transcript records tool names and commands but not reasoning text, we cannot distinguish "verification build" from "repair build" with certainty; `B_repair` uses the stricter definition (post-adoption `write_file` or an explicit `project build` command).

---

## 2. B2 — migrate_signature win/tie/TEXT-win comparison (40 tasks)

Task-level outcomes (S_TEXT and S_HYBRID = PASS count over 3 replicates):

| Outcome | Tasks |
| --- | ---: |
| HYBRID win (S_HYBRID > S_TEXT) | 13 |
| Tie | 18 |
| TEXT win (S_TEXT > S_HYBRID) | 9 |

### 2.1 Static task properties (medians by outcome group)

| Property (median) | HYBRID win (n=13) | Tie (n=18) | TEXT win (n=9) |
| --- | ---: | ---: | ---: |
| Changed definitions | 3.0 | 2.5 | 2.0 |
| Call sites to changed entity (fixture) | 4.0 | 3.5 | 3.0 |
| Reference count of changed entity (fixture) | 10.0 | 8.5 | 7.0 |
| Reference diff lines | 12.0 | 10.0 | 8.0 |
| Direct caller functions | 1.0 | 1.0 | 1.0 |
| Indirect caller functions | 0.0 | 0.0 | 0.0 |

Descriptively, HYBRID wins skew toward tasks with a larger change surface (more changed definitions, more call sites, more diff lines). The group cells are small (9–18 tasks) and the static features are textual approximations; treat the gradient as a suggestive pattern only.

### 2.2 Interaction cost by outcome group (HYBRID medians)

| Outcome | Median tokens (HYBRID) | Median API turns (HYBRID) |
| --- | ---: | ---: |
| HYBRID win (n=13) | 99,574 | 27 |
| Tie (n=18) | 89,017 | 26.5 |
| TEXT win (n=9) | 81,054 | 24 |

HYBRID wins are the most token-intensive tasks; task difficulty and tool rejection both inflate HYBRID cost (see 2.3), so this should not be read as "more spending causes HYBRID wins."

### 2.3 Central mechanism finding: migrate_signature tool failure at the executor level

The frozen transcripts show a decisive asymmetry between **attempt** and **successful adoption**:

| Metric | migrate_signature HYBRID |
| --- | ---: |
| Sessions with ≥1 semantic attempt | 120 / 120 (100%) |
| Semantic calls dispatched | 335 |
| Semantic calls `ok` | 6 (1.8%) |
| Semantic calls `rejected` | 329 (98.2%) |
| Sessions with ≥1 ok adoption | 5 / 120 (4.2%) |
| Median first attempt turn | 5 |
| Median first ok adoption turn | 21 |

The model attempted `migrate_signature` in **every** HYBRID session, early (median turn 5), and was rejected in 98.2% of calls. Rejection reasons (top counts):

| Rejection reason (excerpt) | Count | Notes |
| --- | ---: | --- |
| could not add parameter to `<fn>` | 158 | 18 distinct target functions; the model supplied the exact function/param/type/arg required by the reference diff (e.g., `job.acquire_job`, `limit`, `i64`, `1`) |
| module source missing: `<module>` | 131 | module-path resolution failures (e.g., `session.alva`, `src/migration`, `batch.alva`) |
| no call site updated by migrate_signature | 31 | call-site update failure |
| other | 9 | remaining rejection messages |

The dominant rejection class — `could not add parameter to <fn>` — occurs even when the model supplied the exact target function, parameter, type, and call-site argument required by the ground-truth reference diff (e.g., `job.acquire_job`, `limit`, `i64`, `1`). This is an **executor/harness-level functional failure of the migrate_signature semantic route in the frozen run**, not a model refusal or recognition failure.

Consequences for interpretation:

1. Affordance recognition for migrate_signature was effectively **complete** (attempted 120/120, at median turn 5) — the low "adoption" figure previously implied by ok-call counts does **not** mean the model failed to recognize the tool.
2. The migrate HYBRID arm ran almost entirely as TEXT-with-failed-semantic-attempts: the 6 ok adoptions occur in only 5 tasks (C119, C128, C129, C141, C153), of which C119 and C153 are HYBRID wins and C128 is a TEXT win — no clear per-task causal link between successful adoption and outcome.
3. The small HYBRID task-level advantage in migrate_signature (+0.0583 session-level; 13/9/18 win/tie/loss split) **cannot be attributed to successful semantic adoption**. Candidate explanations that remain open: prompt/tool-surface context effects, attempt-and-reject feedback, or sampling noise. None of these can be separated in this frozen design.

This is the single most important mechanism-level limitation of the E5 migrate_signature arm and should be stated explicitly in any downstream use of the family-level result.

---

## 3. B3 — rename_entity ceiling (40 tasks)

Both arms are at the correctness ceiling:

| Arm | Tasks | Sessions | PASS |
| --- | ---: | ---: | ---: |
| TEXT | 40 | 120 | 120 (100%) |
| HYBRID | 40 | 120 | 120 (100%) |

HYBRID adoption is complete and clean: **120/120 sessions adopted**, 180 ok calls, **0 rejected** calls; 40/40 tasks adopted in all 3 replicates; median first ok adoption at turn 5.

### 3.1 Interaction burden at the ceiling

| Metric (median per session) | TEXT | HYBRID | HYBRID vs TEXT |
| --- | ---: | ---: | ---: |
| Total tokens | 52,159.5 | 44,631.5 | **−14.4%** |
| Reasoning tokens | 1,043 | 749.5 | −28.1% |
| API turns | 21 | 19 | −9.5% |
| Tool calls | 20 | 18 | −10.0% |
| Reads | 5 | 5 | 0% |
| Writes | 1 | 0 | — |
| Checks (`project check`) | 6 | 5 | −16.7% |
| Builds (`project build`) | 2 | 2 | 0% |
| MAX_STEP_CAP sessions | 1 | 0 | — |

At the correctness ceiling, the semantic route is associated with a consistent efficiency gain: fewer tokens, fewer reasoning tokens, fewer turns and tool calls, and zero text writes (the rename is performed by the tool rather than by editing files). HYBRID sessions adopt early (median turn 5) with no rejection, and no HYBRID session hits the step cap.

---

## 4. B4 — interaction mechanisms by family × arm

All 12 cells below come from `INTERACTION-MECHANISMS.csv`. TEXT and TV arms have no semantic mutation tools by design, so their attempt/adoption columns are 0.

### 4.1 Correctness, cost, and interaction volume

| Family | Arm | N | PASS rate | Median tokens | Median turns | Median tools | Median checks | Median builds |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| set_effect | TEXT | 120 | 39.2% | 62,881 | 22 | 21 | 7 | 2 |
| set_effect | HYBRID | 120 | 39.2% | 66,390 | 21 | 20 | 6 | 2 |
| set_effect | TV | 24 | 45.8% | 78,537 | 23.5 | 22.5 | 6 | 2 |
| rename_entity | TEXT | 120 | 100% | 52,160 | 21 | 20 | 6 | 2 |
| rename_entity | HYBRID | 120 | 100% | 44,632 | 19 | 18 | 5 | 2 |
| rename_entity | TV | 24 | 100% | 56,351 | 21.5 | 20.5 | 5 | 2 |
| migrate_signature | TEXT | 120 | 69.2% | 67,949 | 23 | 22 | 8 | 2 |
| migrate_signature | HYBRID | 120 | 75.0% | 87,545 | 26 | 25 | 7 | 2 |
| migrate_signature | TV | 24 | 87.5% | 77,544 | 24 | 23 | 7 | 2 |
| neutral | TEXT | 144 | 100% | 37,071 | 19 | 18 | 5 | 2 |
| neutral | HYBRID | 144 | 100% | 30,388 | 16 | 15 | 4 | 2 |
| neutral | TV | 24 | 100% | 68,413 | 25.5 | 24.5 | 5.5 | 2 |

### 4.2 Tool status and step-cap behavior

| Family | Arm | Tool failures (rejected rows) | Malformed calls | MAX_STEP_CAP | Capped but PASS | Adoption (ok) | Attempt rate | First ok turn | First attempt turn |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| set_effect | TEXT | 1,073 | 0 | 11 | 6 | 0/120 | 0% | — | — |
| set_effect | HYBRID | 1,012 | 0 | 8 | 4 | 81/120 | 67.5% | 15 | 15 |
| set_effect | TV | 170 | 0 | 1 | 1 | 0/24 | 0% | — | — |
| rename_entity | TEXT | 945 | 0 | 1 | 1 | 0/120 | 0% | — | — |
| rename_entity | HYBRID | 782 | 0 | 0 | 0 | 120/120 | 100% | 5 | 5 |
| rename_entity | TV | 167 | 0 | 2 | 2 | 0/24 | 0% | — | — |
| migrate_signature | TEXT | 1,120 | 0 | 12 | 10 | 0/120 | 0% | — | — |
| migrate_signature | HYBRID | 1,327 | 0 | 24 | 22 | 5/120 | 100% | 21 | 5 |
| migrate_signature | TV | 192 | 0 | 6 | 6 | 0/24 | 0% | — | — |
| neutral | TEXT | 1,043 | 0 | 3 | 3 | 0/144 | 0% | — | — |
| neutral | HYBRID | 893 | 0 | 3 | 3 | 0/144 | 0% | — | — |
| neutral | TV | 166 | 0 | 0 | 0 | 0/24 | 0% | — | — |

Notes:

- "Tool failures" counts every rejected tool row in the transcript, including rejected `run_shell` commands (workspace-confinement/command checks) **and** rejected semantic calls. For migrate HYBRID, 329 of the 1,327 rejections are `migrate_signature` rejections (see 2.3); for rename and set_effect HYBRID the semantic calls were never rejected, so their tool-failure totals are entirely other-tool rejections.
- No malformed calls were recorded in any session.
- Neutral HYBRID shows the lowest token/turn/tool volume of any applicable arm while preserving 100% correctness and 0/144 semantic adoption — consistent with the confirmatory neutral-safety PASS.

### 4.3 Unavailable metrics

The frozen evidence schema does **not** contain per-call latency, wall-clock session time, or model reasoning text. Only reasoning-token counts are available (median by cell in `INTERACTION-MECHANISMS.csv`). Any downstream claim about speed, latency, or reasoning content therefore requires a separate measurement and cannot be derived from this package.

---

## 5. Semantic tool census (HYBRID arms only)

| Family | Tool | ok | rejected |
| --- | --- | ---: | ---: |
| set_effect | set_effect | 81 | 0 |
| rename_entity | rename_entity | 180 | 0 |
| migrate_signature | migrate_signature | 6 | 329 |

The rename_entity semantic route functioned as designed (100% session adoption, 0 rejections, early use, measurable efficiency gain at the correctness ceiling). The set_effect route functioned when invoked (0 rejections, correct targets) but was adopted in only 67.5% of sessions and late; adopted-PASS vs adopted-FAIL splits 45/36 with OBL-002 as the dominant failure predicate. The migrate_signature route was attempted universally but failed at the executor level in 98.2% of calls, making successful semantic adoption effectively unavailable for that family in the frozen run.

---

## 6. Key readings and cautions

1. **The HYBRID mechanism is not uniform across families.** rename_entity shows clean, early, 100%-adopted semantic operation with an efficiency gain at a correctness ceiling. set_effect shows selective, late adoption that is strongly associated with PASS but did not move session-level correctness (47/47 tie with TEXT). migrate_signature shows universal attempts defeated by executor rejection, so its small HYBRID advantage cannot be credited to the semantic affordance.
2. **Do not interpret adoption rates as model recognition rates.** set_effect 67.5% adoption could be recognition or choice; migrate_signature 100% attempt with 4.2% ok adoption is an executor failure; rename 100% adoption is genuine usage. The three families therefore measure different things in this run.
3. **The migrate_signature arm is a degraded treatment.** Any claim that E5 evaluated the migrate_signature semantic affordance must be qualified: the affordance was effectively non-functional in the live harness (329/335 calls rejected), even though the frozen tool schema advertised it. This is a harness-implementation finding from the frozen evidence, not a model outcome.
4. **All of the above is exploratory and schedule-dependent-free but not confirmatory.** No preregistered gate changes. If migrate_signature is to be interpreted as a tested affordance, the executor-level failure documented here should be resolved and the arm re-run under a new protocol; that decision is outside the scope of this analysis.

---

*Generated 2026-09-04 from frozen E5 evidence. Read-only analysis; no model calls; no frozen-artifact modification.*
