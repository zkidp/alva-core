# Semantic Integration Evidence — CONFIRMATORY-01

> **Status:**
> EVIDENCE NOTE
> compiler intervention: **CLOSED / NO-GO**
> sequence-level subanalysis: **CLOSED**
> agent-verification hypothesis: **INCONCLUSIVE / NOT PROMOTED**
>
> This note is **not an RFC** and does not introduce a new intervention. It reads the
> frozen CONFIRMATORY-01 evidence after RFC-0005→0008 + Layer A. No new agent runs,
> no task changes, and no outcome changes are permitted.

## 1. Research question

> **When the agent has already reached successful semantic construction and mutation,
> why does integration into observable program behavior still fail?**

Four candidate mechanisms are separated:

```text
I1 — impact/location uncertainty
     The agent does not know which consumer / dispatch / dependent location
     must also be connected.

I2 — value/argument grounding uncertainty
     The agent reaches the right integration location but uses the wrong
     observable value / binding / runtime source.

I3 — semantic judgment error
     Relevant structure/input is available, but predicate, polarity,
     boundary, business rule, or scenario semantics are wrong.

I4 — verification insufficiency
     The mutation is made, but verification before/around commit does not
     establish the relevant behavioral obligation.
```

I4 is deliberately split into two meanings:

```text
I4-Q  verification quantity/depth ("too little checking")
I4-S  semantic coverage ("checks exist but do not test the business obligation")
```

## 2. Evidence population

Primary population for this note:

```text
TREATMENT runs       32
TREATMENT PASS       22
TREATMENT FAIL       10
```

The 10 TREATMENT failures from the frozen refined taxonomy are:

```text
r11  t07  G3 constructability
r15  t03  G8/G9 timeout+build
r19  t16  G6a local semantic logic
r37  t14  G6b wiring + benchmark-contract caveat
r40  t14  G3 constructability
r45  t04  G3 constructability
r49  t08  G6b/c semantic integration
r52  t08  G8/G9 timeout+build
r53  t10  G6c + G7 semantic integration/completeness
r64  t11  G6d validation-boundary semantics
```

Thus:

```text
post-mutation semantic-integration failures = 5/10 T failures
distinct tasks                            = 5
clean after contract audit               = 4 tasks
benchmark artifact                        = t14/r37
```

CONTROL is not used to define the residual taxonomy; it is used only for paired
supporting evidence such as r63↔r64.

## 3. Coarse TREATMENT PASS vs FAIL comparison

The frozen published per-run mechanism data permits a deterministic comparison of
run-level counts. For TREATMENT, the 10 FAIL rows were summed directly; the 22 PASS
means are the exact remainder from the frozen 32-run TREATMENT totals.

| metric (mean/run) | T PASS (n=22) | T FAIL (n=10) | post-mutation FAIL (n=5) |
|---|---:|---:|---:|
| AEP ops | 83.18 | 293.40 | 291.00 |
| checks | 3.18 | 12.60 | 8.00 |
| commits | 1.18 | 2.90 | 2.40 |
| aborts | 1.23 | 15.80 | 4.60 |
| inspect total | 29.68 | 83.10 | 79.00 |
| first-commit op index | 109.36 | 231.20 | 232.00 |
| wall seconds | 688.24 | 2057.12 | 1834.44 |
| input tokens | 7.42M (22 observed) | 26.09M (8 observed, 2 timeout missing) | 33.40M (5 observed) |
| construction calls | 3.64 | 12.50 | 16.20 |
| construction failures | 0.27 | 0.60 | 0.20 |

These are **descriptive, not causal**; task difficulty and failure state are confounded.
However they rule out one simplistic explanation:

> **TREATMENT failures are not characterized by doing less checking or committing
> unusually early on average.**

The post-mutation failures perform ~2.5× the checks of PASS runs, ~2.7× the inspections,
~3.5× the AEP operations, and reach first commit substantially later. Therefore
**I4-Q ("the agent simply did too little verification") is not supported by the coarse
counts**.

This does **not** rule out I4-S: structural/type/build checks may be plentiful while
still failing to establish the task's behavioral obligation.

## 4. Matched TREATMENT pairs: check quantity is not a stable separator

Three tasks contain a direct TREATMENT PASS/FAIL replicate contrast.

| task | PASS run | FAIL run | checks P/F | ops P/F | inspect P/F | first commit P/F | wall P/F | input tokens P/F |
|---|---|---|---:|---:|---:|---:|---:|---:|
| t16 | r18 | r19 | 1 / 2 | 29 / 40 | 14 / 12 | 41 / 36 | 136s / 178s | 0.88M / 1.60M |
| t10 | r56 | r53 | 22 / 5 | 386 / 408 | 118 / 127 | 408 / 266 | 1934s / 2868s | 54.16M / 42.01M |
| t11 | r61 | r64 | 1 / 10 | 39 / 230 | 17 / 69 | 63 / 123 | 258s / 915s | 1.25M / 21.28M |

Direction changes by task:

- t16 FAIL has slightly more checks than PASS;
- t10 PASS has far more checks than FAIL;
- t11 FAIL has far more checks than PASS.

Therefore there is **no monotone "more check ⇒ PASS" or "less check ⇒ FAIL" pattern** in
the matched evidence. Any future verification hypothesis must be about *what obligation
is checked*, not merely the number of checks.

## 5. Integration failure model and knowledge ownership

Argument/source provenance vocabulary:

```text
ARG-COMPILER  authoritative binding / relation already represented by compiler/AIR
ARG-SPEC      explicitly required by public task text but not compiler-owned
ARG-RUNTIME   observable runtime / fixture input
ARG-HIDDEN    only hidden verifier contains the required value
ARG-INFERRED  requires business-semantic reasoning; no authoritative source
```

Actionability:

```text
A — compiler-actionable
    compiler knows the decisive relationship and current interface does not expose it

B — partially compiler-actionable
    compiler can expose structure/reachability, but not decide the business value/rule

C — not compiler-actionable
    correctness is principally public-spec/business-semantic judgment

D — benchmark artifact
    verifier expectation cannot be derived from public contract/runtime
```

### Case table

| run/task | mechanism | incorrect/missing knowledge | ownership / provenance | actionability |
|---|---|---|---|---|
| **r19/t16** | **I3** predicate/polarity error | insufficient-balance branch polarity inverted even though new floor clause was locally correct | **spec-known / ARG-SPEC + ARG-INFERRED** | **C** |
| **r37/t14** | **I2** argument wiring | `extra_hours` scenario values were not observable from public task/runtime | **hidden-only / ARG-HIDDEN** | **D** |
| **r49/t08** | **I2 + I3** source/parameter integration | `summary(alerts)` was implemented against a hard-coded scenario dataset and without the required parameterization | **spec-known + graph structure / ARG-SPEC** | **B** |
| **r53/t10** | **I1 + I3 (+G7)** dispatch integration | `edge` was miswired to list behavior; required list-facing path was not made reachable from driver dispatch | **compiler-known reachability + spec-known intent** | **B** (structural subproblem is A-candidate) |
| **r64/t11** | **I3** boundary semantics | legal multi-space variant rejected; malformed `AB-12` accepted | **spec-known / ARG-SPEC + ARG-INFERRED** | **C** |

### Distribution

After the contract audit:

```text
clean compiler-actionable A                0 tasks
partial compiler-actionable B              2 tasks (t08, t10)
non-compiler semantic C                    2 tasks (t16, t11)
benchmark artifact D                       1 task  (t14)
```

The structural part of t10 is an **A-candidate**, but one task cannot satisfy the
predefined intervention gate.

The dominant clean signal is therefore not "the compiler knows one missing relation
that the agent repeatedly lacks." It is a heterogeneous boundary between:

```text
compiler-owned structure/reachability
+
spec-owned behavioral intent
+
agent-owned semantic judgment
```

## 6. Candidate-mechanism verdicts

### I1 — impact/location uncertainty

**Observed, but sparse.**

The clearest case is t10/r53. The compiler can represent the new API and driver graph,
and can in principle expose reachability/caller structure. But the evidence does not
show the same missing-impact shape across ≥3 distinct held-out tasks.

**Verdict: REAL SIGNAL, BELOW INTERVENTION THRESHOLD.**

### I2 — value/argument grounding uncertainty

Two apparent cases split after contract audit:

- t08/r49: clean public-contract integration error;
- t14/r37: hidden-only benchmark artifact.

There is no ≥3-task recurring authoritative-source failure.

**Verdict: HETEROGENEOUS, NO UNIFIED COMPILER GAP.**

### I3 — semantic judgment error

Clean evidence spans t16 and t11, with additional I3 components in t08 and t10.
These are polarity, scenario wiring, dataset/parameter semantics, and validation
boundaries. The compiler can validate structure and types but cannot infer the correct
business predicate merely from the graph.

**Verdict: STRONGEST CLEAN RESIDUAL FAMILY, PRIMARILY AGENT/SPEC-SIDE.**

### I4 — verification insufficiency

The **quantity** form is contradicted by coarse and matched counts: FAIL trajectories
often check more, not less.

The **semantic-coverage** form remains plausible: the existing checks can be green while
the hidden behavioral obligation is still wrong.

However current public derived artifacts do not preserve enough event ordering/target
detail to mechanically distinguish consumer reinspection, argument-source inspection,
or obligation-aware post-mutation verification depth.

**Verdict: I4-Q NOT SUPPORTED; I4-S PLAUSIBLE BUT SEQUENCE-LEVEL EVIDENCE PENDING.**

## 7. Sequence-level gate — COMPLETED

The published `CONFIRMATORY-01-MECHANISM.json` contains run-level counts and first-*
indices, but it does not contain the completed-event sequence required to recover:

```text
inspect after last mutation
check between final mutation and commit
consumer revisit before/after mutation
argument-source inspection
mutation after a failed check
project check/build after the final mutation
```

Those values **must not be reconstructed from totals**.

A deterministic raw-session extractor (`analysis/semantic_integration_landmarks.py`)
was specified for, and executed against, the frozen host evidence. It:

- reads only `RUNLOG.json` + frozen `session.jsonl`;
- counts only `item.completed`;
- makes zero model calls;
- mutates no frozen evidence;
- emits PASS / FAIL / five-post-mutation aggregates plus per-run primitive landmarks;
- labels target matching as heuristic and does not treat it as proof of semantic dependency.

Execution results are reported in §11. Aggregate-inferred PMV0–PMV4 proxy
scores are not used; target matching remains heuristic and is not treated as
proof of semantic dependency.

## 8. Predefined GO gates and decisions

### Integration compiler intervention

Required:

```text
>=3 distinct held-out tasks
+
same recurring integration failure shape
+
decisive relationship is compiler-known
+
measurable repeated error/churn
+
RFC-0005→0008 + Layer A cannot expose it
```

Observed:

```text
same recurring clean compiler-known shape: <3 tasks
actionability ownership: mixed B/C/D
```

> **DECISION: NO-GO. Do not author RFC-0009 / wiring API from CONFIRMATORY-01.**

### A1 / change completeness

Clean G7 remains below the existing threshold and is not the dominant TREATMENT residual.

> **DECISION: PROMISING BUT NOT DOMINANT. A1 remains deferred.**

### Agent-side planning / verification investigation

The first half of the gate has support: ≥3 tasks contain post-mutation errors where
structure is broadly available but semantic integration is wrong. The second half
requires a repeated PASS/FAIL difference in post-mutation verification behavior.

Coarse check-count evidence does **not** supply that difference and in fact rejects a
simple "more checks" story. Sequence-level measurement (§11) found a repeated
commit-then-rework difference and a modest final-window verification gap, but no
clean *obligation-relevant* consumer/source verification difference across ≥3 tasks;
target matching is heuristic.

> **DECISION: INCONCLUSIVE / NOT YET PROMOTED.**
>
> §11 does not establish a clean *obligation-relevant* consumer/source
> verification difference across ≥3 tasks, so the second half of this gate is
> **not met**. Reopening requires new held-out evidence; it would promote an
> agent-side verification investigation — not automatically a compiler RFC.

### No new intervention

Given heterogeneous ownership, sparse compiler-actionable evidence, and no single
mechanism meeting the gate:

> **DECISION: KEEP THE FROZEN CONTROL-PLANE STACK. NO NEW INTERVENTION YET.**

## 9. What this changes in the Alva research model

CONFIRMATORY-01 no longer supports the simple progression:

```text
discovery -> construction -> operand -> mutation -> A1 completeness
```

The evidence instead inserts a boundary layer:

```text
discovery / grounding
        ↓
constructability
        ↓
operand robustness
        ↓
mutation
        ↓
SEMANTIC INTEGRATION CORRECTNESS
    ├── compiler-owned structure/reachability
    ├── spec-owned behavioral intent
    └── agent semantic judgment
        ↓
change completeness (A1; still deferred)
        ↓
behavioral verification
```

The central result is not that semantic integration requires a new tool. It is that the
residual errors cross ownership boundaries, so **the next intervention cannot be chosen
until the compiler-known subset is separated from spec/agent-owned semantics**.

## 10. Closing verdict

> **Semantic integration correctness is a real residual cluster, but
> CONFIRMATORY-01 does not identify a single compiler-interface defect that justifies a
> new RFC.** The clean post-mutation failures are split between partially
> compiler-actionable structural integration and non-compiler business-semantic
> judgment, with one benchmark-contract artifact. Failures also perform *more*, not
> less, checking on average, so verification quantity is not the missing mechanism.
> No additional intervention or analysis is justified from CONFIRMATORY-01
> alone. Reopening requires new held-out evidence. RFC-0009 and A1 remain
> deferred.

### Evidence references

- `CONFIRMATORY-01-FINAL-INTERPRETATION.md`
- `CONFIRMATORY-01-MECHANISM.json`
- `CONFIRMATORY-01-MECHANISM-AGGREGATE.json`
- `CONFIRMATORY-01-SECONDARY-ANALYSIS.json`
- `CONFIRMATORY-01-TASK-CARDS.md`
- `analysis/trajectory_read_g67.py`

---

## 11. Sequence-level measurement (executed 2026-08-19/20)

The frozen-host raw-session extractor
(`analysis/semantic_integration_landmarks.py`) was executed against the frozen
`RUNLOG.json` + `session.jsonl` (item.completed only; zero model calls; raw
evidence unmodified). Output:
`SEMANTIC-INTEGRATION-LANDMARKS.json`.

> Extractor fix applied before execution: no-arg AEP tools (commit/check/
> abort) carry the shell's closing quote as the last token
> (`commit_transaction'`); the tool-name capture now strips trailing
> `'`/`"`. Without the fix, commits/checks were under-counted to ~0.

### TREATMENT PASS vs FAIL vs post-mutation FAIL (mean/run)

| metric | T PASS (22) | T FAIL (10) | POST5 (5) |
|---|---:|---:|---:|
| successful mutations | 31.05 | 136.00 | 160.00 |
| commits | 1.09 | 2.30 | 2.20 |
| checks (check_transaction) | 2.45 | 9.40 | 7.60 |
| failed checks | 1.32 | 5.10 | 4.00 |
| inspect total | 31.91 | 85.80 | 82.20 |
| inspect after first mutation | 16.95 | 68.00 | 69.00 |
| inspect after last mutation | 2.77 | 2.70 | 3.40 |
| check after first mutation | 2.45 | 9.40 | 7.60 |
| check before first commit | 2.41 | 4.20 | 4.80 |
| check between last mutation and final commit | 1.41 | 0.80 | 0.80 |
| project verify after first mutation | 5.45 | 6.60 | 5.80 |
| project verify after last mutation | 5.18 | 3.70 | 3.60 |
| gencode inspect after first/last mutation | 2.68 / 2.55 | 4.60 / 2.00 | 4.20 / 2.80 |
| modified targets | 16.50 | 47.60 | 51.40 |
| modified-target preinspected / reinspected | 0.23 / 0.41 | 0.20 / 0.80 | 0.00 / 0.20 |

Boolean rates:

| behavior | T PASS | T FAIL | POST5 |
|---|---:|---:|---:|
| mutation after failed check | 36% | 90% | 80% |
| mutation after first commit | 9% | 70% | 100% |
| modified-target preinspected (any) | 4.5% | 20% | 0% |
| modified-target reinspected (any) | 18% | 30% | 20% |

### What the sequence-level data shows

1. **I4-Q remains not supported**: FAIL trajectories perform ≈3× mutations,
   ≈3.8× checks, ≈2.7× inspections and ≈2.1× commits — more work, not less.
2. **Commit-then-rework is the strongest repeated behavioral separator**:
   mutation after first commit 9% (PASS) vs 70% (FAIL) vs 100% (POST5);
   mutation after a failed check 36% vs 90% vs 80%. FAIL trajectories are
   substantially more likely to re-edit after the first commit, consistent
   with unstable or premature convergence. This is descriptive and does not
   establish that post-commit rework causes failure or that the first commit
   had already failed the behavioral obligation.
3. **Final-window verification shows a modest, same-direction difference**:
   check between last mutation and final commit 1.41 (PASS) vs 0.80 (FAIL);
   project verify after last mutation 5.18 vs 3.70. Direction matches the
   hypothesis but the gap is smaller than the commit-then-rework signal.
4. **Consumer/source verification proxies are weak and noisy**: modified-target
   reinspection rates are low in both arms (18% vs 30% vs 20%); target matching
   is command-argument heuristic and must not be read as dependency proof.

### Updated verdict (post-sequence extraction)

```text
I1 impact/location          REAL SIGNAL, BELOW THRESHOLD (t10 only)
I2 value/argument           HETEROGENEOUS (t08 clean, t14 artifact)
I3 semantic judgment        STRONGEST CLEAN RESIDUAL (agent/spec-side)
I4-Q verification quantity NOT SUPPORTED
I4-S verification coverage PLAUSIBLE; repeated difference is commit-then-rework
                            + modest final-window gap, not clean consumer/source
                            coverage -> agent-side verification investigation:
                            INCONCLUSIVE / NOT YET PROMOTED
```

No new intervention is justified by the sequence-level data. RFC-0009 remains
**NO-GO**; A1 remains **PROMISING BUT NOT DOMINANT / deferred**; the frozen
control-plane stack stays **FROZEN**.
