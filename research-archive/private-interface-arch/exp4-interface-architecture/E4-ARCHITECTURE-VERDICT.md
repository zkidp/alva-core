# E4 / E4R — architecture verdict (shortlisting, post-hoc corrected view)

> Date: 2026-08-29 · Status: **SHORTLISTING VERDICT (pilot-level)**.
> Basis: original E4 96-run (frozen, 54/96), E4R 32-run (frozen, 15/32),
> A11 concordance-corrected sensitivity (REPAIR-02), conditional cost, and
> post-hoc failure coding. This is a **shortlisting** verdict for the next
> architecture direction, not a confirmatory statistical claim.

## 1. Correctness summary (task-unit)

| arm | E4 raw | corrected composite sensitivity |
|---|---:|---:|
| TEXT | 12/24 | 18/24 |
| TEXT_VERIFY | 12/24 | 18/24 |
| HYBRID | 15/24 | **21/24** |
| FULL_ALVA | 15/24 | 18/24 |

## 2. Cost summary (prompt tokens per verifier-PASS run)

```text
TEXT           ~8.1k      (E4 and E4R)
HYBRID        ~27-33k
TEXT_VERIFY   ~45-51k
FULL_ALVA     ~62-69k
FULL_ALVA FAIL cell mean  ~150-194k prompt (severe structured-op churn)
```

## 3. Mechanism observations

```text
A) TEXT vs TEXT_VERIFY: identical per-task correctness in E4; TV costs
   5-6x more. The control plane alone adds cost, not correctness.
B) HYBRID's advantage is concentrated in adopted semantic affordances:
   A02/A07 (set_effect) 4/4 adopted-and-PASS vs TEXT/TV 0/4. On tasks
   without a matching affordance it falls back to text (A05/A10 passed
   without migrate_signature adoption).
C) FULL offers no corrected-correctness advantage over TEXT (18/24 vs
   18/24) at the highest cost and the worst failure churn.
D) Structured scaffolding is not valueless: A08 (empty-record syntax
   gap) was solvable 1/2 by FULL when text arms failed (C/F coding).
E) Task identity dominates: after repair, A06 flipped 8/8 (authoring
   defect), A03 text arms 6/6 (FULL churn), while A08/A11 remain
   hard for reasons independent of the interface (syntax gap;
   under-specified value requirement).
```

## 4. Verdict (shortlisting)

```text
FULL structured mutation as the mandatory path : NOT shortlisted
  (no correctness gain, highest cost, worst failure churn)
TEXT_VERIFY control plane without affordances  : NOT shortlisted
  (same correctness as TEXT at 5-6x cost)
TEXT baseline                                  : viable but flat
HYBRID (optional adaptive semantic affordances): SHORTLISTED
  - highest corrected correctness (21/24)
  - cost far below FULL, benefit tied to adopted
    task-matched affordances (set_effect)
  - degrades gracefully to text otherwise
```

## 5. Recommended next architecture direction

ALVA's agent-facing interface should pivot toward an **optional /
adaptive semantic-affordance layer** (HYBRID-shaped): text editing by
default, with a small set of high-leverage, task-matched semantic
operations (e.g., `set_effect`) offered when applicable, rather than a
mandatory 42-op structured mutation surface.

## 6. Boundaries and caveats

- Pilot scale (12 tasks, 2 reps); corrected view is post-hoc sensitivity,
  not confirmatory.
- The HYBRID advantage is +3 over TEXT concentrated in two set_effect
  tasks; a confirmatory E4 on top-2 architectures remains required before
  any project-level pivot claim.
- A08/A11 remain only partially explained; no additional model runs are
  authorized by this verdict.
- Original E4 (54/96) and E4R (15/32) freezes are unchanged and remain the
  pre-registered ground truth.
