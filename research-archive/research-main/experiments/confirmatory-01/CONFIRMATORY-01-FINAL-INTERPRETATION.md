# CONFIRMATORY-01 — Final Interpretation

> Status: **FINAL (2026-08-19/20)** · closes the CONFIRMATORY-01 evidence chain:
> primary → secondary → mechanism → G6/G7 separation → contract-observability
> audit → residual research question.

---

## 1. Executive verdict

> **Primary efficacy was not supported.**
> The frozen treatment stack produced only a small observed AVCR increase
> relative to the RFC-0005 control baseline (0.6875 vs 0.625; Δ=+0.0625), far
> below the preregistered Δ_min=0.5 and without support from the exact paired
> sign-flip test (p=0.3125).

> **However, the treatment substantially reduced interaction cost and
> search/churn while preserving approximately the same behavioral coverage.**

The primary endpoint and the efficiency story must be kept separate: the
first is a preregistered no-go, the second is a descriptive but robust
secondary result. Neither is allowed to absorb the other.

---

## 2. Primary result

```text
CONTROL AVCR    20/32 = 0.625
TREATMENT AVCR  22/32 = 0.6875
Δ               +0.0625
p               0.3125   (exact task-level sign-flip, one-sided, H0: Δ ≤ 0)
randomization interval [-0.125, +0.125]

12/16 tasks tie (d_i = 0)
3 tasks favor treatment by +0.5 (t04, t07, t12)
1 task favors control by −0.5 (t16)
```

Verdict:

> **End-to-end AVCR improvement not demonstrated.**

Mechanism results are explanatory material and must not soften this verdict.

---

## 3. Secondary efficiency result

```text
scenario coverage   0.861 → 0.867  ≈ unchanged
wall mean           1582s → 1116s  (~−30%)
wall median         1295s → 486s   (~−62%)
input tokens        17.33M → 12.40M (~−28%)
total tokens        17.40M → 12.45M (~−28%)
```

Token means are computed over runs that report turn-level usage (8 timeout
runs — 6 CONTROL / 2 TREATMENT — do not expose usage and are excluded; the
missing-data rule from the frozen protocol applies, no rerun).

**Replicate reliability (arm-specific; descriptive secondary):**

```text
CONTROL   12/16 = 75.0%
TREATMENT 10/16 = 62.5%
pooled    22/32 = 68.8%
```

TREATMENT was faster but not more stable at the task×replicate level. This
is descriptive and carries no significance claim, but it is consistent with
the aggregate pattern: the treatment improved semantic execution efficiency,
not semantic decision reliability.

> These are secondary/descriptive improvements and do not alter the primary
> efficacy verdict.

---

## 4. Mechanism transfer

```text
UNKNOWN_TOOL       −73%   (18.56 → 5.09)
create_* guessing  −88%   (1.03 → 0.13)
binary probing     −50%   (1.25 → 0.63)
AEP ops            −29%   (210 → 149)
abort              −38%   (9.34 → 5.78)
check              −39%   (10.09 → 6.13)
inspect            −31%   (66.9 → 46.4)
first commit       −35%   (op index 226 → 147)
```

> **First mutation position was effectively unchanged (~41 vs ~42), while
> first commit occurred ~35% earlier under treatment.**

The intervention did not make the agent start mutating earlier; it made the
agent converge from first mutation to a committable state with far less
discovery/repair/abort/check churn.

---

## 5. Three-stage bottleneck migration

```text
Stage 1 — Discovery / grounding
FORMAL-72:
high tool/entity uncertainty

        ↓ RFC-0005

Stage 2 — Semantic constructability / control-plane friction
RFC-0006 / RFC-0007 / Layer A / RFC-0008

        ↓

Stage 3 — Semantic integration correctness
CONFIRMATORY-01:
Agent can often discover, construct and commit,
but still miswires arguments, dispatch, boundaries,
or business semantics.
```

> **The dominant residual bottleneck did not cleanly migrate to change
> completeness. Instead, the evidence points primarily to semantic
> integration correctness after successful construction and mutation.**

---

## 6. G6 vs G7

### G6 — mutation correctness (refined taxonomy)

```text
G6a  local semantic logic          r19  (t16  branch polarity inverted)
G6b  consumer wiring / argument    r37  (t14  driver extra_hours wiring; benchmark caveat)
                                   r49  (t08  summary dataset wiring)
G6c  dispatch integration          r53  (t10  edge miswired to score_all)
G6d  validation boundary           r64  (t11  rejects A 1 2 3, accepts AB-12)
```

### G7 — change completeness (clear cases)

```text
r53/t10        driver "all" scenario branch omitted (mixed with G6c)
r63/t11 CONTROL normalize change not implemented at all
```

> **A1/change completeness remains plausible, but was not the dominant
> residual mechanism in CONFIRMATORY-01.**

Status: **PROMISING BUT NOT DOMINANT** — clear G7 spans only two distinct
tasks (t10 partial/mixed, t11 via CONTROL), below the ≥3 clean-G7 threshold
defined for promoting A1.

---

## 7. Case study: r63 (CONTROL) vs r64 (TREATMENT), task t11

```text
CONTROL r63:
54.4M input tokens · 322 ops · 1 commit
normalize = is_valid(raw) only — no separator handling
did not implement the required normalization change
→ G7

TREATMENT r64:
21.3M input tokens · 230 ops · 4 commits
normalize strips '-'/' ' with a structural guard —
accepts A-123/B 007/C-999, rejects A-12 (correct),
but rejects valid "A 1 2 3" and accepts invalid "AB-12"
→ G6d
```

> **Treatment converted “did not implement the requested semantic change”
> into “implemented the change, but with an incorrect edge-case semantics,”
> at substantially lower interaction cost.**

This summarizes the entire confirmatory in one pair:

> **search competence improved faster than semantic judgment quality.**

> Interpretive note: the r63/r64 pair is an **illustrative case study
> consistent with the aggregate pattern** (tokens/wall reduction, failure
> migration, G6-dominant residual); it is not an independent causal endpoint
> and is not used to prove the mechanism by itself.

---

## 8. Contract caveat

> t14 contained an underspecified driver-scenario contract: hidden verifier
> expectations for `extra_hours` were not derivable from the public task or
> runtime inputs.

Consequences:

- the run is **not deleted**;
- the primary analysis is **not changed**;
- r37 is **not treated as a clean treatment semantic-correctness failure** —
  it is recorded as G6b with a benchmark-contract caveat.

The same audit was applied to t08, t10 and t11; those verifier expectations
are derivable from the public obligations and stand as clean G6/G7 evidence.

---

## 9. Status of next research directions

> **Semantic integration correctness is a research direction, not an
> intervention.**

Current evidence supports "there is a residual cluster"; it does not yet
support "the compiler should provide a new wiring API".

```text
semantic-integration correctness
STATUS: EVIDENCE NOTE / INVESTIGATION CANDIDATE

A1 / change completeness
STATUS: PROMISING BUT NOT DOMINANT

new RFC
STATUS: NOT JUSTIFIED
```

No new agent experiments, no ablations, no new RFC authoring, and no
feature-per-single-case design should follow from this document.

---

## 10. Methodological lessons

### Ceiling / Δ_min

CONTROL AVCR = 0.625 implies a maximum achievable mean uplift of:

```text
1 − 0.625 = 0.375
```

The frozen threshold:

```text
Δ_min = 0.5
```

is therefore **unreachable** at the observed baseline. The verdict must not
be changed retroactively, but the next protocol must re-derive Δ_min (or the
baseline) so that the threshold is inside the feasible range.

### Tie structure

12/16 task ties ⇒ n_nonzero = 4, so the smallest one-sided sign-flip p-value
achievable is:

```text
1 / 2^4 = 0.0625 > 0.05
```

Even four nonzero task effects all favoring treatment cannot reach α=0.05.
Future sensitivity analysis must therefore simulate the **paired tie
probability / replicate structure / baseline ceiling**, not only the mean
effect.

### Leave-one-task-out robustness (t14 contract caveat)

t14 was the only task with an underspecified driver-scenario contract.
Its task-level difference was a tie (d = 0), so excluding it does not move
the estimate:

```text
full 16-task Δ       = +0.0625, p = 0.3125
leave-one-out t14    = +0.0667 (n=15), p = 0.3125 (unchanged)
LOO range (all 16)   Δ ∈ [+0.0333, +0.1000], p ∈ [0.125, 0.5]
```

Every leave-one-out deletion leaves the primary conclusion unchanged
(nonsignificant, far below Δ_min).

---

## Closing verdict

> **CONFIRMATORY-01 did not support a broad end-to-end AVCR improvement from
> the frozen compiler-owned control-plane stack. However, the treatment
> substantially reduced agent-side probing, control-plane churn, token
> consumption, and time-to-commit while maintaining approximately the same
> behavioral coverage. The resulting failure distribution shifted away from
> discovery and operation-grounding failures toward post-mutation semantic
> correctness, especially consumer wiring, dispatch integration, and
> validation-boundary errors. Change completeness remains a plausible
> downstream bottleneck, but the current evidence does not justify promoting
> A1 to the dominant next intervention. The next research target is semantic
> integration correctness, initially as an evidence-driven decomposition
> problem rather than a new RFC.**

---

## Evidence provenance

- Execution: 64/64 VALID; completeness + validity audit PASS (schedule
  64/64 exact, evidence 64×3, no 402, binary/docs hashes pinned).
- Incidents: INCIDENT-EXEC-01 (r24–r61, first 402 wave) and
  INCIDENT-EXEC-02 (r54–r64, second 402 wave) — both handled per the
  preregistered rerun policy; evidence archived on the host.
- Frozen artifacts (committed in `research/`):
  - `CONFIRMATORY-01-EVIDENCE-FREEZE.json` (RUNLOG SHA
    `755532831F35198CF9976F8BA3E263A9A94A302801786BAA7B2ECFCEA044ACFF`,
    schedule SHA `C415FEDD…`, 192 file hashes)
  - `CONFIRMATORY-01-PRIMARY-ANALYSIS.json`
  - `CONFIRMATORY-01-SECONDARY-ANALYSIS.json`
  - `CONFIRMATORY-01-MECHANISM.json`
  - `CONFIRMATORY-01-MECHANISM-AGGREGATE.json` (incl. refined G6/G7
    taxonomy, contract-observability audit, r63/r64 paired case study)
- Analysis discipline: completed-only extraction contract; token landmarks
  N/A (turn-level usage only); all numbers above are frozen and reproducible
  from the committed artifacts.
- Reproducibility scope: **derived analyses are reproducible from the
  published derived-data artifacts**; execution provenance is
  cryptographically pinned (hash manifest), but raw execution logs, the
  held-out corpus, and the execution harness are not public — full
  end-to-end reproduction is therefore **not claimed**.
