# ALVA Research Line — Final Status (`STATUS.md`)

> **Date:** 2026-12-02
> **Status:** `CLOSED — RESEARCH LINE CONCLUDED`
> **Scope closed:** The custom-language (`.alva`) and structured semantic-graph editing (AIR/AEP) research line for coding agents. No further model runs, compiler feature expansions, or prototype builds are authorized under this program.

---

## 1. Summary Verdict

Across preregistered controlled studies on both ALVA and real open-source Python repositories, the central hypothesis—that a dedicated AI-native language and transactional AST/graph-editing interface outperforms strong text-based coding agent workflows—**was not supported**.

Every frozen study, negative/mixed result, incident, and hash-pinned manifest is preserved unmodified as an auditable empirical record.

---

## 2. Frozen Evidence Ledger

| Study / Milestone | Tag / Commit | Scale & Comparator | Final Disposition |
| --- | --- | --- | --- |
| **FORMAL-72** | `experiments/formal-72/` | 72 runs (RFC-0005 OFF vs ON) | Frozen — RFC-0005 alone insufficient |
| **CONFIRMATORY-01** | `CONFIRMATORY-01-FINAL` | 64 runs (v0.9 vs v0.14.1 stack) | **Primary efficacy NOT SUPPORTED** (AVCR 0.625 → 0.6875, p = 0.3125); secondary interaction friction reduced (tokens −28%, median wall −62%) |
| **LANGUAGE-EVIDENCE-01** | `experiments/language-evidence-01/` | Zero-LLM cross-language & JSV workloads | Frozen — evidence-gated language evolution base |
| **SPEC-WEIGHT-00 / BEHAVIORAL-ABSTRACTION-00** | `spec-weight-00-final` / `behavioral-abstraction-00-final` | Controlled diagnostic checks | **CLOSED / HOLD** — no compiler change authorized |
| **SPEC-AVAIL-00** | `spec-avail-00-final` | 6 sealed third-party OSS issues | **CLOSED / MIXED** — 7/10 obligations unclassifiable/non-adjudicable upstream; no checker bottleneck replicated |
| **P38 & RDR-01** (`alva-core`) | `6090293` / `5cc33a5` | Guarded publication vs equal-evidence Git+tests; prior-art audit | **NO_OBSERVED_INCREMENTAL_VALUE**; `.alva` not shown irreplaceable |
| **p1-transfer-rq1-realrepo** | `b91684508` | 95 scientific SWE-bench runs (2 models, Normal vs Compact) | **TRANSFER_NOT_REPLICATED** — 62/95 resolved, 0 patch-apply failures, 0 `PASS_TO_PASS` regressions (0/6,191) |
| **SYNTAX-01** | `studies/syntax-01/` | 72 slots (S-expr vs Old/New Compact) | Completed — New Compact raised first-pass 8/24 → 19/24 and cut tokens/published by 82% |
| **SCALE-01** | `3e93be475` | 36-slot pilot (S1 & S4; T0 vs T1 vs N on matched New Compact syntax) | **O3 STOP** — at S4, Native `N` (4/6, 1.094M tok/correct) lost to `T0` (5/6, 0.744M) and `T1` text+LSP (6/6, 0.662M) |
| **TOOL-FALSIFICATION-01** *(internal go/no-go gate only; non-publishable)* | `3cdf8d601` | 95 `p1-transfer` sessions (33 unresolved vs 62 resolved; V2 audit 27/30) | Tool 3 (differential patch oracle) and Tool 1 (runtime debug: 19.9% vs 32.0%) **falsified**; residual Bucket A (78.1% vs 55.7%) reflects pre-edit reading/localization on hard tasks, where `T1` (LSP/Serena) already occupies the primary margin → **program stopped** |

---

## 3. What This Program Established

1. **Surface syntax friction ≠ graph-interface advantage.** Removing S-expression bracket errors via a familiar compact syntax (`SYNTAX-01`) eliminated the main failure mode of text edits; once both sides shared that syntax (`SCALE-01`), **text editing plus symbol navigation (`T1`) beat fine-grained native semantic operations (`N`)** because multi-turn tool calls pay a compounding prompt-history cost.
2. **Edit mechanics are largely solved by modern models.** In real repositories (`p1-transfer`), patch-apply failures and invalid tool calls were both zero, and `PASS_TO_PASS` regressions were zero. Passive version/scope guards add no decision advantage over matched Git + diff + test baselines (`P38`).
3. **The remaining bottlenecks lie upstream and in project context, not in edit representation.** Most unresolved real-repo sessions never reached code editing (23/33) or stalled on hard comprehension/localization problems, while real issue reports frequently lack machine-adjudicable formal specifications (`SPEC-AVAIL-00`).

---

## 4. State of Frozen Assets

- **`zkidp/alva-core`** (`main` @ `6806667`, release `v0.14.1-preview.3`): archived developer preview (compiler, AIR/AEP, MCP, integrations). No further language/interface expansion planned.
- **`zkidp/alva-research`** (`main`): immutable archive of preregistered protocols, analysis scripts, derived results, and hash manifests.
- **`zkidp/alva-research-private`** (`64a16afe`): archived manuscript packages (`p1-agent-interface`, `p2-language-evolution`, `p3-bottleneck-diagnosis`) and frozen submission bundles; available for standalone submission decisions without reopening experimental work.

---

## 5. Closing Note

Closing ALVA closes the specific hypothesis that a new language and structured AST/graph editing interface beats mainstream text + symbol-navigation coding agents. Practical agent tooling work moving forward should start from **real, recurring project-specific context and operational safety guardrails** observed in day-to-day workflows, rather than speculative general-purpose language or benchmark interventions.
