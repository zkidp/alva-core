# SPEC-AVAIL-00 — Post-Freeze Sensitivity Analysis 01

```text
status        : POST-FREEZE ANALYSIS — not a preregistered hypothesis
date          : 2026-08-24
script        : sensitivity.py (pure function of frozen coded fields)
inputs        : phase-c/C1-SPECIFICATION-CODING.md, phase-c/C2-CHECKER-CODING.md
rules         : CODING-TAXONOMY.md, DIAGNOSTIC-GATES.md (transcribed, not modified)
frozen verdict: UNCHANGED — this analysis revises nothing
```

> This analysis was written after the packet outcome was known. It is a
> sensitivity analysis, not a preregistered hypothesis, and no frozen verdict
> is revised by it. It exists because an external review identified
> single-coder dependence as the study's largest validity risk, and because
> the review noted that surviving alternative reasonable codings matters more
> than any single agreement coefficient.

## 0. Reproduction check

The script re-derives the packet result from the frozen coded fields and
asserts it before running any ablation:

```text
W2-1  PARTIAL -> PARTIAL_UNRESOLVED      W1  NON_CODEABLE
W3-1  YES     -> INGESTION_BLOCKED       W2  MIXED
W3-2  YES     -> INGESTION_BLOCKED       W3  INGESTION_DOMINANT
W4-1  YES     -> INGESTION_BLOCKED       W4  MIXED
W4-2  PARTIAL -> PARTIAL_UNRESOLVED      W5  MIXED
W5-2  PARTIAL -> PARTIAL_UNRESOLVED      W6  MIXED
W6-1  PARTIAL -> PARTIAL_UNRESOLVED

packet outcome MIXED            unplaceable 7/10
```

Matches `phase-d/DECISION.md` exactly. **[OK]**

---

## 1. Headline: both binary collapses manufacture a verdict, and they
## manufacture opposite ones

The taxonomy's ternary actionability coding is the paper's most distinctive
methodological choice. Collapsing it in either direction is what a study
without that choice would have done.

| actionability coding | packet outcome |
|---|---|
| **PARTIAL kept (frozen)** | **MIXED** |
| PARTIAL → YES | `SPECIFICATION_INGESTION_DOMINANT` |
| PARTIAL → NO | `SPECIFICATION_AVAILABILITY_DOMINANT` (at threshold 3/6) |

The same seven obligations, the same checker baseline, the same frozen
dominance rule. Rounding PARTIAL up says the bottleneck is ingestion.
Rounding it down says the bottleneck is specification availability. Keeping
it says neither is established.

This matters beyond wording, because the packet's own consequence rule is
keyed to the outcome:

```text
DIAGNOSTIC-GATES.md, consequence rule
  SPECIFICATION_INGESTION_DOMINANT   -> future packet: ingestion / interface exposure
  SPECIFICATION_AVAILABILITY_DOMINANT -> future packet: specification representation
  MIXED                              -> no packet authorized
```

A binary coding would not merely have reported a different number. **It would
have authorized a subsequent engineering work packet** — and which one
depended entirely on the rounding direction.

---

## 2. Robustness of the frozen result

### 2.1 Packet threshold

Frozen threshold is `>= 4 of 6`. Varied to 3 and 5:

| threshold | ternary (frozen) | PARTIAL → YES | PARTIAL → NO |
|---|---|---|---|
| 3/6 | MIXED | INGESTION_DOMINANT | **AVAILABILITY_DOMINANT** |
| **4/6** | **MIXED** | INGESTION_DOMINANT | MIXED |
| 5/6 | MIXED | INGESTION_DOMINANT | MIXED |

Under the frozen coding the outcome is **invariant to the threshold**. The
threshold is therefore not doing the work; the actionability coding is.

Note the asymmetry: PARTIAL → YES flips the outcome at every threshold, while
PARTIAL → NO flips it only at the most permissive one. Rounding up is the
more dangerous error.

### 2.2 Leave one workload out

Threshold held at 4. All six single-workload drops:

| dropped | ternary | PARTIAL → YES |
|---|---|---|
| W1 | MIXED | INGESTION_DOMINANT |
| W2 | MIXED | INGESTION_DOMINANT |
| W3 | MIXED | INGESTION_DOMINANT |
| W4 | MIXED | INGESTION_DOMINANT |
| W5 | MIXED | INGESTION_DOMINANT |
| W6 | MIXED | INGESTION_DOMINANT |

No single workload drives the frozen result. Dropping W3 — the only
`INGESTION_DOMINANT` workload — does not change the packet outcome, because
one dominant workload was already far below the threshold.

The manufactured `INGESTION_DOMINANT` under PARTIAL → YES is equally robust,
which is the point: **a manufactured verdict does not announce itself by
being fragile.**

---

## 3. What this costs the primary claim

Reported without softening.

The paper's primary claim is that **7 of 10 obligations could not be placed**.
Under either collapse it becomes **3 of 10**:

| coding | unplaceable | composition |
|---|---|---|
| ternary (frozen) | 7/10 | 3 source-ambiguous + 4 partial |
| PARTIAL → YES | 3/10 | 3 source-ambiguous + 0 partial |
| PARTIAL → NO | 3/10 | 3 source-ambiguous + 0 partial |

So the claim decomposes into two parts with **different robustness**:

```text
3 source-ambiguous    invariant under every ablation run here.
                      Determined before the actionability field is read.

4 partial             unplaceable *because the frozen taxonomy declines to
                      place PARTIAL obligations*. Collapse the coding and
                      they are all placed.
```

A reviewer is entitled to say the four partials are unplaceable by
construction. The response is not that this is wrong, but that it locates the
empirical content correctly:

> The finding is **that four of seven adjudicable obligations are PARTIAL** —
> an obligation-level judgement made against the sealed bundle. The taxonomy's
> refusal to place them is the correct handling of that finding, not the
> finding itself. Section 1 above shows what placing them anyway would have
> produced.

The paper must state the 7 as `3 + 4` with these different robustness
properties, and must not present it as one homogeneous number.

---

## 4. What this does not do

- It is **not** independent re-coding. Every field value is the original
  coder's. This analysis varies the *aggregation* of those fields, not the
  fields themselves. Inter-coder reliability remains unmeasured and remains a
  stated threat.
- It does **not** address the checking-baseline limitation. `VISIBLE` and
  `RELATION` are `NO` for all seven obligations, so no perturbation of the
  checker-side coding is meaningful without a second baseline.
- It does **not** revise any frozen verdict.

---

## 5. Reproduce

```bash
python sensitivity.py
```

Pure function, no dependencies, no randomness, no network. Asserts the frozen
result before reporting any ablation and fails closed if it does not
reproduce.
