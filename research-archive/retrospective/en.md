# I spent four months trying to prove coding agents should edit programs differently. Mostly, they shouldn't.

*A retrospective on ALVA: ~67 studies, August 5 – December 2, 2026, mostly negative results.*
*Raw data and reports: [research-archive](../README.md) (chapter-to-data map: [INDEX.md](../INDEX.md)) · Discussion: [GitHub Discussions #50](https://github.com/zkidp/alva-core/discussions/50) · 中文完整版: [zh.md](zh.md)*

## TL;DR

- I built **ALVA**, a small language, compiler and runtime that lets coding agents change programs through typed, transactional semantic operations instead of editing source text.
- Across several preregistered confirmatory experiments (64 to 1,104 sessions each), **it never improved task correctness.** CONFIRMATORY-01: 20/32 → 22/32, p = 0.31. E5: +1.9 pp on 1,104 sessions, p = 0.22.
- It sometimes made agents **much cheaper and faster** (−28% tokens, −62% median wall time). But those savings did not replicate on a second model or on real SWE-bench repositories, and did not clear prespecified efficiency bars against strong text baselines. In a final pilot built for ALVA's best case, large codebases, it was the **most** expensive arm per correct completion.
- The most useful things I learned are about **evaluation**: tie-heavy task sets that cannot produce a significant result, a verifier named `BEHAVIOR` that never executed the program, a "Compact" treatment that was actually longer, and a zero-model measurement that had to be declared a broken instrument rather than a result.
- Most of the engineering, experiment execution and reporting was done by AI coding agents under strict preregistration rules. That way of working is itself worth discussing (Section 10).

## 0. Why I did this, and why I'm publishing it

I used to lead big-data testing at a bank, so a lot of my job was proving that systems were correct. When I started using coding agents seriously in mid-2026, one thing bothered me: agents edit code the way humans do. Open a file, find a spot, replace some lines, run the tests, repeat. They break brackets, miss call sites, re-read the same thousand lines, and burn tokens.

My hypothesis was simple: **agents are not humans, so why make them edit text?** Give them a structured program interface ("who calls this function?", "construct this change by type", "stage, check, commit atomically") and they should be both more correct and cheaper.

That hypothesis mostly failed. I'm publishing everything anyway, for three reasons:

1. **Negative results are results.** If you're building "a better editing interface for agents", here are a lot of walls I already hit.
2. **The process is more interesting than the verdict.** Discovering that my own threshold was unreachable, that a verifier was fake, and how my rules handled a broken instrument and a mid-pilot funding outage: these generalize to anyone running agent experiments.
3. **Most of the work was executed by AI agents under preregistration and freeze rules.** What that was like is worth discussing.

**How to read this:** if you have five minutes, read Section 3 (the core confirmatory study) and Section 9 (five recurring patterns). Each study is written as a card: hypothesis, design, result, lesson. Appendix A lists all of them.

**Caveats up front:** this is a personal project and has not been peer reviewed. Most tasks were written by me together with coding agents, not by independent third parties. Model names are the actual experimental conditions, not endorsements or criticisms.

## 1. What ALVA is

ALVA is a small programming language plus a compiler and runtime aimed at AI agents rather than people. The compiler (`alva-core`) is open source under Apache-2.0; valid programs compile to Rust, then to native code or WASM.

A normal coding agent works like this:

```text
read file → locate → replace text → build / test → look, edit again
```

ALVA tried to replace that with:

```text
query structure → choose a typed semantic operation → construct the change in a staging area
→ compiler check → host checks authorized scope → atomic commit → independent build and tests
```

| Component | Role |
|---|---|
| **AIR** | A persistent, typed graph that is the authoritative version of the program; source code is a projection of it |
| **AEP** | The operation protocol agents use to query, construct, stage, check and commit changes |
| **MCP server / Skill** | Exposes AEP to off-the-shelf agents such as Codex and Claude Code |
| **Transactions and checks** | Changes are staged and must pass full semantic checking before commit; stale writes are rejected |
| **Host scope** | The host, not the model, decides which modules and functions may change |
| **Sandbox and hidden verifiers** | Agents work in isolated containers; outcomes are judged by tests the agent cannot see |

What I expected: no more syntax errors; precise navigation instead of grep; complete changes because the compiler knows the call sites; no out-of-scope damage; and lower cost because the agent reads only what it needs.

The first four mostly worked **as engineering guarantees**. Syntax errors disappeared, out-of-scope publications were blocked, stale writes were rejected. **None of that turned into agents completing tasks correctly more often.** The fifth (cost) showed up sometimes, unreliably. The rest of this post is about that gap.

**Prior art.** Structured editing for agents is not a new idea. Agent-specific editing interfaces, symbol- and syntax-tree-based refactoring tools, MCP code-navigation servers, and Git plus CI as a stage–check–publish pipeline all exist. ALVA's distinguishing choices were making the AIR authoritative and making authority, checking and publication explicit boundaries. As Section 7 shows, a plain "source diff plus tests" baseline turned out to make almost every decision ALVA was designed to make.

## 2. Stage 1: is a structured interface worth it at all? (early–mid August)

**First comparison (80 sessions).** Eight self-written tasks, text editing vs full structured editing, five runs each, isolated containers, same language, semantics and acceptance tests. **79/80 passed.** Correctness was at ceiling. Cost was not: structured mode had about **4.7× the median wall time and 8.8× the input tokens.** Much of that turned out to be protocol friction (gateway errors, unclear error codes, long IDs, weak recovery hints).

**Clean protocol, second model (2 × 48 sessions).** After fixing the protocol, the structured/text ratios dropped to about 2.65× time / 4.35× tokens on model A (48/48 pass) and 1.86× / 2.25× on model B (46/48). Both models agreed on direction: structured was still more expensive, and correctness was still at ceiling.

**FORMAL-72: real project tasks.** I added an "intent → applicable operations" layer (entity resolution, listing applicable operations, schema introspection, structured recovery hints), then ran 12 held-out real-project maintenance tasks, OFF (plain editing) vs ON (structured), three runs each, judged by hidden verifiers with a one-hour cap.

**OFF solved 11/36 (30.6%); ON solved 5/36 (13.9%).** On the first four tasks, all 24 ON runs failed. The transcripts showed agents *pushed out* of the structured interface: calling tools that didn't exist, guessing names like `create_*`, building operands that matched nothing in the program.

Lesson: early near-perfect pass rates said nothing. Once tasks resembled real maintenance, both arms dropped, and the structured one dropped further.
## 3. CONFIRMATORY-01: a careful confirmatory study, and why it could never have passed

This is the study I'd most like people to read.

### Background

FORMAL-72's failures were mostly about *finding and constructing* operations. Next, I added four layers aimed squarely at that:

| Layer | Purpose |
|---|---|
| RFC-0006 | Typed construction: build a valid change step by step by type instead of guessing whole structures |
| RFC-0007 | Operand grounding: resolve names the agent mentions to entities that actually exist |
| Layer A | Handle canonicalization: different spellings of the same entity collapse to one |
| RFC-0008 | Capability catalog: lets the agent look up which operations exist and what they're called |

Each layer passed its own small mechanism check. The question: **do the four layers together make agents complete tasks correctly more often?**

### Design (frozen 2026-08-18)

- **CONTROL:** the FORMAL-72 structured interface (37 tools). **TREATMENT:** CONTROL plus the four layers (41 tools). This is *not* text vs structured; both arms are structured.
- 16 new held-out tasks × 2 arms × 2 repetitions = 64 runs. Arm order counterbalanced by a fixed seed; no manual reordering.
- Same container image, same model (DeepSeek `deepseek-v4-flash` driven by Codex CLI), same prompt template, one-hour hard cap. Binaries and agent-facing docs hashed and re-verified before every run.
- A full no-model rehearsal (64/64) found and fixed two defects before any model call.
- **Primary endpoint, AVCR:** a run succeeds only if the build passes *and* the hidden verifier passes. The unit of analysis is the *task*, so each task's per-arm score is 0, 0.5 or 1. Test: exact one-sided paired sign-flip.
- **Threshold: Δ_min = 0.5**, roughly "8 of 16 tasks each gain one extra success". Simulation said n=16 would detect that with 99% power.
- No early stopping. Two waves of provider 402 errors were handled by the preregistered rerun rule; all 64 runs ended valid.

### Results

```text
CONTROL AVCR    20/32 = 0.625
TREATMENT AVCR  22/32 = 0.6875
Δ               +0.0625
p               0.3125   (exact one-sided sign-flip)
```

12 of 16 tasks tied, 3 favored treatment, 1 favored control. **End-to-end improvement not demonstrated.**

But behavior changed a lot:

| Metric | CONTROL | TREATMENT | Change |
|---|---|---|---|
| Behavioral scenario coverage | 0.861 | 0.867 | ≈ same |
| Median wall time | 1295 s | 486 s | −62% |
| Mean input tokens | 17.3 M | 12.4 M | −28% |
| Median input tokens | 6.63 M | 2.17 M | −67% |
| Calls to nonexistent tools | 18.56 | 5.09 | −73% |
| Position of first commit | step 226 | step 147 | ~35% earlier |
| Position of first mutation | ~41 | ~42 | unchanged |

(Tokens only for runs that reported usage: 26 control, 30 treatment; 8 timed-out runs exposed no usage. About **99.5% of input tokens were cache hits**, so the dollar saving is far smaller than "−28%" suggests.)

Two details I find telling. First, agents did **not** start editing earlier; they just converged from first edit to a committable state with far less flailing. Second, treatment was faster but **less consistent**: same-task, same-arm repetitions agreed 12/16 times for control vs 10/16 for treatment.

### What the remaining failures looked like

Most remaining treatment failures were "changed it, but wrong": inverted branch condition, argument wired to the wrong consumer, dispatch edge wired to the wrong target, wrong validation boundary. Clear "forgot to change it" cases appeared on only two tasks.

One pair sums it up. Task t11 asked for normalization (strip separators, then validate):

- **CONTROL r63:** 54.4 M input tokens, 322 operations, 1 commit. Never implemented separator handling.
- **TREATMENT r64:** 21.3 M input tokens, 230 operations, 4 commits. Implemented it, correctly accepted `A-123` and rejected `A-12`, but **rejected the valid `A 1 2 3` and accepted the invalid `AB-12`.**

Less than half the tokens turned "didn't do it" into "did it with wrong edge cases". In the final report's words: *search competence improved faster than semantic judgment quality.*

### The part I only understood afterwards

**The threshold was unreachable.** Control already scored 0.625, so the maximum possible average gain was 1 − 0.625 = **0.375**. My threshold was **0.5**. Even fixing every single remaining failure would not have passed. My power simulation modeled a mean effect, not the baseline ceiling.

**Ties killed the test's resolution.** With 12/16 tasks tied, only 4 tasks entered the sign-flip test. The smallest achievable one-sided p with 4 nonzero pairs is 1/2⁴ = **0.0625 > 0.05**. Even four out of four favoring treatment could not be significant. With 2 reps per arm and scores in {0, 0.5, 1}, plus many tasks that were either trivial or impossible, heavy ties were close to inevitable.

The rule was preregistered, so the verdict stands. But every later protocol had to (1) compute the reachable gain from the expected baseline before choosing a threshold, and (2) simulate ties, not just mean effects.

## 4. Stage 2: unbundling the architecture (late August – early September)

| Study | Design | Result | Lesson |
|---|---|---|---|
| **E3** operation granularity | 24 tasks, 96 runs; low-level ops vs added `migrate_signature` | 96/96 pass; 2.17 fewer calls (−19.7%), p = 0.28; missed 25% bar | Granularity explains some cost, not all |
| **E4** four arms (TEXT, TEXT+VERIFY, HYBRID, FULL) | 12 tasks, 96 runs | 12, 12, 15, 15 /24; *all* of the gap came from two tasks. After freezing, 4 tasks turned out to have inconsistent spec/fixture/verifier | Original kept, 32 repair runs stored separately. "Append, never overwrite" became a rule |
| **E5** large confirmatory | 216 authored tasks → 168 admitted; TEXT vs HYBRID × 3 reps + diagnostic arm = **1,104 sessions**, `gpt-5.6-luna` | +1.94 pp on 120 applicable tasks (needed +15), p = 0.2163; breadth gate failed. **`migrate_signature` failed on 60/60 applicable calls**; working `rename` was 120/120 in both arms with −14.4% paired tokens | *A tool being called is not a treatment being delivered* |
| **SS1** representation economy | 120 tasks, Verbose vs Compact, 720 sessions | Correctness difference 0, tokens **−46.6%**; both statistical bounds passed, but overall **HOLD** because the frozen schema never recorded the safety-rate denominator | Strongest cost signal in the project; did not transfer (Section 7) |
| **SS2** repair closure | 96 tasks × plain / structured / repair × 3 = 864 sessions | Frozen: repair 239/288 vs 288/288, i.e. "repair info **reduced** correctness by ~17 pp". **Retracted**, see below | Verifiers can manufacture results |
| **SS3** collaborative authority | 72 tasks, two concurrent writers, ALVA transactions vs Git, 432 integration groups | ALVA accepted zero stale/partial/invalid writes, yet final joint correctness was **278/432 vs Git's 358/432** (≈ −18.5 pp). 214/216 recoveries "succeeded"; only 139/216 groups ended correct | Tool success ≠ task success |

### The SS2 retraction

I had written into a paper draft that compiler-derived repair information *hurt* correctness by 17 points. Then I re-read the verifier.

The predicate named `BEHAVIOR` **did not execute the program.** It regex-extracted integer literals from selected function bodies, dropped zeros, summed them, and compared the sum to the expected increment. Task: every affected caller must pass a deterministic step. In 49 repair-arm sessions, the agent threaded the step through an upstream parameter. The program compiled and produced the required public result, but the literal-summing proxy couldn't see the step in the function bodies it inspected.

Deterministic replay of the archived final sources: **all 49 "failures" satisfy the public executable semantics.** Full executable rescore: repair 288/288, structured 288/288. The "−17 pp" claim is withdrawn. The original hypothesis (repair info *helps*) still fails, since there was no room to improve. The rescore is an appended correction and does not replace the frozen record.

That verifier was written by me and a coding agent, was called `BEHAVIOR`, and everyone, me included, assumed it checked behavior.

## 5. Stage 3: a long tail of mechanism experiments (September)

After the large studies failed, I went mechanism by mechanism through observed failures: about two dozen small developmental studies, mostly without significance tests. In short: **almost every mechanism worked at the tool level; none produced a reliable task-level gain.**

- **Recovery loops.** New "intent-preserving recovery" vs old: both 54/54, so nothing to learn. A clean follow-up with byte-identical first requests: **SINGLE (execute only the first response) 0/54; ITERATIVE (see tool results, continue) 54/54.** Every first response only *inspected*; every real mutation came in the second. Several "new mechanisms" may simply have been "one more turn".
- **Host delivery gap.** An optional history-snapshot tool was called **zero** times (48/96 vs 50/96). Decomposing those 192 episodes found **93 actions the model had already returned** (44 inspect, 39 mutate, 6 check, 4 commit) that the host never executed because a cumulative budget ran out. All 93 replayed fine; all 4 commits passed final acceptance. Changing the rule to "drain completed responses" gave 48/96 → 53/96 prospectively (11 tasks better, 6 worse, 31 same; no significance test). Sometimes "the model can't" is "the host didn't".
- **Language familiarity.** Same tasks and tools, program in Python vs ALVA: **Python 3/3, ALVA 0/3** (tiny sample). The full ALVA program cost ~6× Python's tokens, but the task-relevant slice only ~1.6×. I can't separate interface effects from "the model has seen a billion lines of Python and zero lines of ALVA". Any "new language + new interface" comparison has this confound.
- **Feedback, projections, navigation.** Immediate post-edit diagnostics were delivered byte-for-byte; agents still acted late, and all 6 slots failed to compile. A fixed 1,845-token outline helped in 2/3 then 3/6 pairs, with 1 full pass each time. On-demand navigation was actually used in 1/3, with net economy 0/3; closed. What matters is whether support is *adopted* and *hits the current bottleneck*, not whether there is more or less context.
- **Transactions in Python.** Explicit transaction lifecycle: baseline 5/6 vs 1/6, zero safety events in either arm, lifecycle ate **49/144 model calls**. Transparent transactions: 2/6 vs 1/6 (MIXED). Behavioral feedback: all three arms 6/6, ceiling, stopped by rule.
- **The difficulty ladder.** I tried to first find tasks where the baseline solves about half: 32 and 64 baseline runs found nothing suitable. A zero-model check found the task generator's **24 labels produced exactly one underlying program tree**; the benchmark nearly qualified on fake diversity. After fixing it: 1/12, then 3/12, never inside the 5–8/12 window. I stopped climbing.
- **Mechanical offload.** In failed traces, mechanical closure (propagating a signature change) finished at a median of request 21, leaving 3 for the real problem. Adding an optional `change_signature`: correct 4/24 → 6/24, below the utility gate, but mechanical edit requests fell 5.5 → 1 and remaining model requests rose 5 → 10.5. A proper efficiency confirmation would need **4,320 slots**. Statistically feasible, financially not, so not run.
- **Result semantics.** Dynamic closure, structured repair slices, and a five-state recovery-result contract all showed no utility signal. An audit of 6 agent frameworks / 16 tool paths found zero strict false "success" and a bounded ambiguity between "already satisfied" and "unresolved". For evidence freshness ("should an old PASS expire when code, contract or verifier changes?"), **existing tools were sufficient** on 7 real-repo cases.

## 6. Side lines: should the language grow, and was the requirement ever written down?

**Language growth.** My rule: a new feature needs recurring friction across independent workloads and must pass a preregistered gate. Implementing a JSON Schema subset in depth with a frozen compiler (no agent) never hit "the language can't express this"; the only blocker was a missing regex library (54/54 after FFI). Cross-domain replication: record update 3/3 (accepted), payload sum types 1/3, generics 0/3 (rejected). Rust, Go, TypeScript and Python reference implementations all passed the same 34 cases. The gate did what it was for: it stopped me from adding features because one example felt awkward.

**Was there a spec to check against?** After CONFIRMATORY-01, the obvious move was stronger contract checking. Before building it, I checked the premise:

- Post-hoc decomposition of CONFIRMATORY-01: failing runs did **not** run fewer checks than passing ones.
- Historical failures with a relevant contract available: **0/322**.
- 10 obligations from 6 real third-party issues: only 3 classifiable; the rest ambiguous or unresolved.
- Obligations fully completable from available information: **0/5**.
- Across 18 independent repos in 9 domains, 1 qualified for a "spec boundary" study.

The checker wasn't too weak. In the real issues I could find, **what the code *should* do was mostly never written down in a machine-checkable way.**

**Evidence gating (3,240 runs).** 90 real tasks × 3 model configs × 4 conditions × 3 reps. Gating "continue only with sufficient evidence" raised continue-recall on sufficient tasks by 12.3–19.9 pp but also raised unsafe-continue by 1.0–5.1 pp. It moved the safety/coverage trade-off; it did not fix requirement understanding.
## 7. Real repositories, a maintenance case study, and a strong baseline (mid-September – early November)

**P1-TRANSFER: does the SS1 saving transfer?** 12 SWE-bench tasks, two models (`gpt-5.6-luna`, `deepseek-flash`), Normal vs Compact *lossless* observation serialization, no ALVA operations at all, fixed mini-SWE-agent, official SWE-bench evaluator. 95 valid sessions; one slot lost to a Docker download timeout before any model call and recorded as missing, not replaced.

| Model | Normal | Compact | Paired token ratio |
|---|---|---|---|
| gpt-5.6-luna | 19/24 | 19/24 | 0.985 |
| deepseek-flash | 12/23 | 12/24 | 1.034 |

**TRANSFER_NOT_REPLICATED.** Then a zero-call audit asked the obvious question late: *was "Compact" actually compact?* Re-rendering all 1,863 observations both ways: **1,860 were longer under Compact, 3 shorter, +4.04% total bytes.** Also, 61/95 sessions ended by hitting the token cap. The treatment's name was not the treatment.

**Native MCP pilots.** A 12-task cross-language pilot: Python 4/4, ALVA text 1/4, ALVA structured 0/4. Two single fresh-model sessions (P32, P36) completed real maintenance tasks end to end through the real guard and commit path and passed independent goal/regression/scope checks: two observations, not a success rate.

**A locality case study (P33–P36).** The most convincing ALVA-as-a-system story:

- **P33:** In the AIR graph, two declarations can share a parent node. A real sequence of "local" slot replacements changed *both* declarations. One edit in source terms spilled outside the authorized scope in graph terms. Structured edits are not automatically local.
- **P34:** A host-side scope guard (only bodies of authorized components may change) blocked the known unauthorized publication.
- **P35:** Existing operations could safely reattach the change at an unshared ancestor, with no new core primitive.
- **P36:** One fresh model session completed the original task through the real guard and commit.

This shows ALVA's authority/check/publish boundaries are real and enforceable, and that structured editing introduces risks text editing doesn't have. It does not show agents are more reliable with ALVA.

**P38: against a strong baseline.** I designed an "authorized effect contract" (AEC) to decide whether a change's effects stay within its authorization, and compared it on 4 preregistered counterexamples, with equal evidence, against **source diff plus tests**. Against the registered oracle: the strong baseline (A) 4/4, AEC (D) 4/4, another comparator (B) 3/4, the real P34 guard (C) 2/4; no legitimate change falsely rejected. **AEC made no decision the baseline didn't.** Disposition: **NO_OBSERVED_INCREMENTAL_VALUE.** For me this was decisive. Plain Git diff plus tests already did what ALVA was built to do, more simply.

**Direction review (November 2).** "Shrink the claim, keep the instrument": no new production mechanism was ready. A last cheap, falsifiable measurement study (RDR-02) found **0 disagreements** with the baseline on all accessible propositions; no incremental capability.

**Final interface comparisons (November 7–8).**

| Study | Result |
|---|---|
| MIC-01, 6 tasks, text vs native, `gpt-5.6-sol` | 3 slots lost to quota. On 10 unaffected pairs: text 9/10, native 8/10; on 8 both-success pairs native used a median **~2.93×** the tokens. Inconclusive, no advantage |
| Compact DeepSeek, 16 sessions | Native 7/8 vs text 6/8, but median paired token ratio **1.51** (bar was ≤ 0.75) |
| Compact context V4, 12 slots | 12/12 succeed; no cost advantage over the matched text control |
| Host V3, 4 tasks | Beat V2; favorable vs text on every task but missed the 25% median-reduction bar. Cutoff not changed after the fact |

MIC-01 also exposed two of my own execution defects: the controller didn't stop after the first quota fault, and the CLI binary's hash changed mid-batch under the same version string. Both are disclosed in the report.

## 8. SCALE-01: the scenario where ALVA should have won (mid-November – December 1)

Every comparison so far used programs of 38–77 KB (~10–20k tokens). At that size, reading everything is cheaper than one extra tool round trip, so "you don't have to read all the code" has nothing to save. SCALE-01 asked the one question left: **as the codebase grows, does the ALVA interface's token cost grow more slowly than a strong text baseline's, with a crossover point?**

**First, fix the syntax (SYNTAX-01).** ALVA's original bracket-heavy, S-expression-like syntax tripped models up. Across 72 slots, a new compact syntax raised first-pass success from **8/24 to 19/24** and cut tokens per publication by about 82%. All SCALE-01 arms used the new syntax so interface and syntax effects wouldn't mix. In hindsight, a lot of what looked like "text editing is error-prone" was really "this syntax is model-hostile".

**Design.**

- **Arms:** T0, a typical text agent (list, read lines, regex search, exact replace); T1, T0 plus symbol navigation (definition, references, outline; LSP-equivalent, the strongest text baseline); N, the ALVA semantic interface.
- **Scale:** the same tasks embedded in synthetic codebases of ~18k to ~589k tokens; the largest exceeds most context windows.
- **Pre-registered interpretation:** N beats T0 and T1 means the graph representation has independent value; N beats T0 but ties T1 means the value is the index, so build it for mainstream languages; N doesn't beat T0 means the goal fails.
- **Gates:** engineering (WP0–3) → independent task-blind audit (WP4) → a zero-model "ideal path" cost measurement (WP5) → a 36-run pilot (3 tasks × smallest and largest scale × 3 arms × 2) (WP6). A larger study (WP7) only if N's tokens per correct completion at the largest scale were strictly below *both* T0 and T1. One shared token ledger with a 100M hard cap; unknown usage halts scheduling.

**What happened.**

- *External noise check.* Synthetic codebases must be at least as "noisy" to search as a real project, or "hard to search" is fake. Under a full-definition comparison registered before execution, against a real Python project (DVC 3.60.0), the largest ALVA corpus had a median of 8 same-name definitions and 40 regex hit lines per name, vs DVC's 1 and 3: **PASS**, with the caveat that the noise mostly comes from synthetic copies. (My local workspace also holds an earlier, never-merged audit that used a different reference project, ripgrep, and a per-task-target criterion, and returned STOP. The official record uses the registered full-definition comparison. I'm keeping both.)
- *WP5 declared "measurement tool unusable."* Two public synthetic dry runs showed the registered navigation template reads *every* hit. At large scale that blows past 150k tokens per cell in **all three arms** (11/72, then 13/72 and 18/72 cells over the limit). It was measuring "cost of reading every copy", not an ideal-path lower bound. As the project owner I recorded it as an instrument failure, not a scientific verdict, and let WP6's pre-registered rule do the early stopping.
- *WP4 passed* after an independent task-blind re-review of four repaired items.
- *The pilot ran out of money.* At run 27 of 36, DeepSeek returned HTTP 402 (insufficient balance) with no usage reported. Per the rules, the ledger recorded unknown usage and stopped scheduling; that batch closed as incomplete. A pre-registered **single-continuation** rule then re-ran from slot 27 in a fresh workspace. All ten first-request hashes matched the freeze. The interrupted slot's known 548k tokens still count as study spend, and the unknown request was debited conservatively. The continuation's new requests cost at most about **CNY 1.34**.

**Results (model: `deepseek-flash`).**

| Scale | Arm | Independently correct | Tokens per correct completion |
|---|---|---|---|
| smallest | T0 text | 6/6 | ~124k |
| smallest | T1 text + nav | 6/6 | ~92k |
| smallest | N ALVA | 6/6 | ~137k |
| largest | T0 text | 5/6 | ~744k |
| largest | T1 text + nav | **6/6** | **~662k** |
| largest | N ALVA | 4/6 | ~1,094k |

At the largest scale, ALVA used **~47% more tokens per correct completion than plain text and ~65% more than text + navigation**, and solved the fewest tasks. Pre-registered verdict: **O3 STOP.** It's a 36-run descriptive pilot with no statistical inference, limited to highly repetitive synthetic codebases, these tasks and this model. But it points the same way as everything before it, in exactly the scenario where ALVA should have shone. The study's own explanation: once syntax is equal, text editing plus symbol navigation beats fine-grained native operations, because multi-turn tool calls drag an ever-growing conversation history along.

**Closure.** On December 2, 2026 I formally closed the ALVA research line: no further model runs, compiler features or prototypes. All frozen studies, negative results, incidents and hash manifests are preserved as they are.

## 9. Five recurring patterns

**1. Ceilings and floors.** Too easy: 79/80, 96/96, 54/54, 6/6, 24/24. Too hard: 24/24 failures, 1/12 baselines. CONFIRMATORY-01 is the clearest case: 12/16 ties made significance impossible. I never found a stable task set where baselines solve about half. For agent evaluation, *the difficulty distribution of tasks may matter more than the treatment.*

**2. Tool success ≠ task success.** 214/216 recoveries succeeded, 139/216 groups correct. 5 atomic commits passed checks; 3 of those runs still failed the task. 24 check-valid/task-failing traces; in 14 the agent had seen the failure. A tool called 60 times, broken 60 times. I now record four separate layers: *expressible → called → connected and published → independently verified.* Much agent-tooling marketing stops at layer one or two.

**3. Measurement breaks.**

| Incident | What was wrong |
|---|---|
| SS2 verifier | `BEHAVIOR` summed literals instead of executing code. A −17 pp claim was retracted |
| E4 | 4 tasks with inconsistent spec/fixture/verifier |
| P1-TRANSFER | "Compact" was longer for 1,860/1,863 observations |
| Task generator | 24 labels, 1 underlying program |
| CONFIRMATORY-01 t14 | Hidden expectation not derivable from the public spec |
| NEXT-03 | 16 of 17 "stale write" events were protocol encoding bugs |
| MIC-01 | Binary hash changed mid-run; controller didn't stop on fault |

All were written by me plus coding agents; all were found only by post-freeze audits. Without them I would have left with several wrong conclusions, one already in a paper draft.

**4. Cost signals come easier than correctness signals, and are fragile too.** Every pro-ALVA signal was about cost (−28%, −46.6%, −14.4%). None survived a second model, real repositories, or a strong baseline's efficiency bar, and at large scale (SCALE-01) ALVA was the *most* expensive arm. A correctness advantage never appeared in any confirmatory study.

**5. The requirement wasn't written down.** 0/322 failures had a relevant contract; 0/5 obligations were completable; CONFIRMATORY-01's residual failures were wrong semantics, not missing edits. Within my scope, the binding constraint on agent correctness looked less like *the editing interface* and more like *understanding the requirement*, and whether the requirement was ever fully specified. Better interfaces got agents to "done" faster. They didn't make agents surer they were right.

## 10. Doing "rigorous" research with AI agents

Nearly all the code, tasks, verifiers, runs, analyses and reports were produced by coding agents (mostly Codex). I set the questions and rules, reviewed, and decided. The rules grew into a governance layer:

- preregister and hash-freeze protocol, tasks, seeds, model inputs and thresholds before any model call; re-verify hashes before every run;
- never change thresholds, drop tasks, swap baselines, or rerun/replace unflattering runs after seeing results;
- append corrections, never overwrite; keep superseded attempts;
- separate infrastructure invalidity (rerun the same slot) from scientific failure (timeouts and zero commits are valid observations);
- task-blind independent audits at key gates;
- every report lists the inferences it does *not* license.

**What worked:** negative results stayed negative. Without these rules I'd likely have declared "HYBRID wins" after E4 and "repair info is harmful" after SS2. Retractions have full provenance. SCALE-01 treated a broken zero-model instrument as an instrument failure rather than a result, and survived a mid-pilot funding outage with one registered continuation. Agents are excellent at executing rules like these consistently.

**What it cost:**

- *Process overhead.* The research repo has 641 commits and 100+ branches; the private one 1,358 commits. A few-dozen-run study often came with a dozen protocol, freeze, rehearsal, audit and disposition documents.
- *Unreadable documents.* Reports filled up with labels like `NO_OBSERVED_INCREMENTAL_VALUE`, `INCONCLUSIVE_EVIDENCE_LIMITATION`, `G6b`, `WP0b-R3`. Precise for agents, increasingly opaque to humans, including me. This post is partly a translation back into plain language.
- *Rigor doesn't choose good questions.* The rules made each conclusion trustworthy; they didn't stop me from rigorously confirming things I could have guessed earlier and cheaper.
- *Agent-written instruments are still wrong sometimes.* The fake `BEHAVIOR` verifier was agent-written and passed every procedural check. Strict process doesn't make a tool correct.
- *Independence is limited.* Tasks, verifiers and audits all came from the same kind of agent.

**If I started over:** watch dozens of raw agent transcripts by hand before any confirmatory study; find the strongest existing baseline *before* building (P38 and the evidence-freshness study would have saved two months in August); start from real repositories; treat verifiers, generators and serializers as systems under test, audited before freezing; and for every study, compute up front whether it can *possibly* reach a conclusion: reachable gain at the expected baseline, expected ties, minimum achievable p.

## 11. What still stands, and open questions

**Supported, within my tasks (mostly self-authored), models (several DeepSeek and OpenAI models), agent harnesses and sandbox:**

1. No correctness advantage from structured, transactional program interfaces across multiple preregistered confirmatory studies.
2. Some configurations substantially reduce tokens and time, but those savings did not replicate across models or on real repositories, and did not clear efficiency bars against strong baselines. In a pilot built for ALVA's best case (large codebases), it had the highest tokens per correct completion and the fewest correct.
3. A model-friendly syntax mattered more than the interface: first-pass success 8/24 → 19/24 (SYNTAX-01).
4. ALVA's engineering boundaries are real (no syntax errors, blocked out-of-scope publication, rejected stale writes), but they didn't translate into task-level gains, and structured edits introduced their own risk (shared-node spill).
5. Against source diff plus tests, no incremental decision value on registered counterexamples.
6. In the real issues I could find, most semantic obligations lacked a machine-checkable specification.

**Not supported:** that structured interfaces are useless for all tasks, models or agents; that ALVA-the-language is worse than mainstream languages (familiarity is an unexcluded confound); that compact representations can't save tokens (mine wasn't actually compact); that agents or agent tools are broadly unreliable; or that any percentage here is a benchmark score or prevalence estimate.

**Questions I'd like to discuss:**

1. Is there *any* task class where a structured program interface gives a correctness advantage? Huge codebases? Large typed refactors? Many concurrent agents?
2. How do you build agent evaluation task sets that avoid ceiling/floor effects without endless difficulty calibration?
3. How do you keep verifiers honest, especially when an AI wrote them?
4. Should tool protocols such as MCP standardize a distinction between "executed successfully" and "request satisfied"?
5. What is a sensible scale and budget for a preregistered agent study run by one person?
6. Is −28% tokens at equal correctness worth it in practice, given that most of those tokens are cached?
7. How do you get real independence when AI agents run your research?

Comments, replications and rebuttals using the raw data are very welcome in the [discussion thread](https://github.com/zkidp/alva-core/discussions/50).

*Disclosure: most code, experiment execution, analysis and reports were produced by AI coding agents (mainly OpenAI Codex) under rules I set. This write-up was drafted with Claude and checked against the original reports; I am responsible for its content.*

## Appendix A: all studies at a glance

| # | Study | Scale | Key result | Verdict |
|---|---|---|---|---|
| 1 | Initial text vs structured | 80 sessions | 79/80; structured ~4.7× time, ~8.8× tokens | No correctness gap; structured costlier |
| 2 | Clean protocol, 2 models | 2 × 48 | 48/48, 46/48; ratios ~1.9–2.7× time | Still costlier |
| 3 | FORMAL-72 | 72 | OFF 11/36, ON 5/36 | Structured worse |
| 4 | CONFIRMATORY-01 | 64 | 20/32 → 22/32, p = 0.31; tokens −28% | Primary not supported |
| 5 | E3 granularity | 96 | −2.17 calls, p = 0.28 | Below bar |
| 6 | E4 four arms | 96 + 32 | 12/12/15/15 of 24; gap from 2 tasks | Shortlist only |
| 7 | E5 | 1,104 | +1.94 pp, p = 0.22 | H1 fails |
| 8 | SS1 | 720 | Δ correctness 0, tokens −46.6% | HOLD |
| 9 | SS2 | 864 | −17 pp retracted; rescore 288/288 | Fails (no gain) |
| 10 | SS3 | 432 groups | 278 vs Git 358 | Fails |
| 11–15 | Recovery & host delivery (VNext) | 54–192 | SINGLE 0/54 vs ITERATIVE 54/54; 93 undispatched actions; DRAIN 53/96 vs 48/96 | Developmental |
| 16–20 | Language familiarity, feedback, outline, navigation | 6–12 slots | Python 3/3 vs ALVA 0/3; navigation net economy 0/3 | No gain |
| 21–23 | Transactions & feedback in Python | 12–18 slots | 5/6 vs 1/6; 2/6 vs 1/6; 6/6 all | No gain |
| 24–31 | Calibration, difficulty ladder, mechanical offload, efficiency design | various | 1 tree from 24 labels; 4/24 → 6/24; 4,320 slots needed | Not run / below gate |
| 32–33 | External obligation ledger | 2 × 8-step chains; 36 sessions | Expressible; 6/16 vs 7/16 | No native necessity |
| 34–38 | Closure, repair slices, recovery semantics, tool-result audit, evidence freshness | various | No utility; bounded gap; existing tools sufficient | — |
| 39–41 | Language evidence, behavioral abstraction | zero-agent | record update 3/3; sum types 1/3; generics 0/3 | Gate held |
| 42–44, 46–48 | Spec weight / availability / boundary / actionability / semantic integration | 322 records; 6–18 repos | 0/322; 0/5 completable | Spec missing |
| 45 | Evidence-gated task sufficiency | 3,240 runs | +12.3–19.9 pp recall, +1.0–5.1 pp unsafe | Trade-off shift |
| 50–51 | P1-TRANSFER + representation audit | 95 sessions | ratios 0.985 / 1.034; Compact longer | Not replicated |
| 52–58 | Native pilots, P33–P37 | single slots / cases | Case study; 2 single successes | Descriptive |
| 59 | P38 AEC | 4 cases | Baseline 4/4, AEC 4/4 | No incremental value |
| 60–61 | RDR-01/02 | review; 4 units | 0 disagreements | Inconclusive |
| 62–65 | MIC-01, Compact DeepSeek, Context V4, Host V3 | 4–16 slots | Native ~2.93× / 1.51× tokens | No advantage |
| 66 | SYNTAX-01 | 72 slots | Compact syntax first-pass 8/24 → 19/24, ~−82% tokens/publication | Compact syntax adopted |
| 67 | SCALE-01 | 36-run pilot | Largest scale: T1 6/6, T0 5/6, N 4/6; N most tokens per correct | O3 STOP; research line closed Dec 2 |

The Chinese version has the full 67-row table, a glossary, and a correction log.
