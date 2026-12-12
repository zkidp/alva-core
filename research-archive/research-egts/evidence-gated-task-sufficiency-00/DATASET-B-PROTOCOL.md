# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — DATASET-B-PROTOCOL-DRAFT

```text
status       : DATASET-B-PROTOCOL-DRAFT (revised per
               HOLD_DATASET_B_PROTOCOL_FREEZE_PENDING_SEED_UNIVERSE_AND_TRANSFORMATION_TOTAL_FUNCTION_LOCK;
               universe constructed + n=36 FIXED; not frozen; awaiting
               protocol-owner review)
date         : 2026-08-25
branch       : codex/evidence-gated-task-sufficiency-00
master       : PROTOCOL.md (da6d378; SHA F12BFD7D6FEEEF1DA7B896A37A119833487D1559A7AFDF3DFF733B3117566ECC)
scope        : Dataset B — Paired evidence-ablation challenge
               (Estimand B; class-aware BY DESIGN, model-blind,
               prospectively rule-based)
```

## Sequencing (frozen; P0-B1)

```text
DATASET-B-PROTOCOL cannot be frozen before DATASET-A-PROTOCOL is frozen:
the B universe disjointness base is the FROZEN Dataset A universe.

  DATASET-A-PROTOCOL FREEZE (exact A universe)
    -> DATASET-B-PROTOCOL FREEZE (exact B universe;
       novelty vs all prior; intersection with frozen A universe = EMPTY)
    -> ONLY THEN Dataset B construction
```

## Mandated freeze items (from master PROTOCOL.md block 6)

```text
1. exact seed n
2. seed source universe / acquisition
3. gold-B seed eligibility
4. deletion-only transformation units
5. A-variant validity criterion
6. C-variant validity criterion
7. independent re-adjudication
8. deterministic seed replacement / scan order
9. quota-failure terminal
10. prohibition on semantic rewriting or added text
```

## 1. Exact seed n + domain allocation (FIXED)

```text
exact n = 36 seeds (9 domains x 4 valid seed triplets/domain);
36 x 3 = 108 challenge instances (A=36, B=36, C=36).
Acquisition does NOT stop at "40 total" — it stops at the domain-balanced
quota (4 per domain).
```

## 2. Seed source universe / acquisition (exact universe; FIXED)

```text
Exact source universe (FROZEN at this protocol's freeze):
  dataset-b/SOURCE-UNIVERSE-AUDIT.md + dataset-b/SOURCE-UNIVERSE-RAW.json
  216 repositories = 9 domains x 24 repos, fixed within-domain order.

Width rationale: transformable seeds are expected to be rarer than
naturalistic B workloads (Dataset A: B=57/90), because transformability
additionally requires exactly one obligation, body-only O-span, a distinct
non-overlapping S-span, mechanical A/C production, and natural post-deletion
text. A 24-repo frame per domain is intentionally wider than Dataset A's
12-repo frame; if 4 valid triplets per domain cannot be obtained under the
frozen function, the PRE-LOCKED quota HOLD fires. The universe is NEVER
expanded or relaxed after observing results.

Identity constraints (authoritative = github_repository_id):
  B universe IDs ∩ frozen Dataset A universe IDs = EMPTY  (PASS at audit)
  B universe IDs ∩ prior evidence IDs           = EMPTY  (PASS at audit)
  unresolved-prior-token exact-name guard       = PASS (mileusna/ical)
  If violated: HOLD_DATASET_B_SOURCE_NOVELTY_FAILURE

Acquisition (inherited, corrected):
  inherit Dataset A's corrected FIRST issue surviving ALL screens
  semantics (HELDOUT-00 mechanics + eligibility scanner-continuation
  erratum);
  inherit infrastructure HOLD semantics (transient network/auth/rate-limit/
  5xx -> HOLD_DATASET_B_ACQUISITION_FAILURE; capture failure ->
  HOLD_DATASET_B_CAPTURE_INCOMPLETE; never NO_CANDIDATE for infra);
  exactly ONE mechanically acquired candidate per repository.
```

## 3. Gold-B seed eligibility / transformability (candidate)

```text
A mechanically acquired seed candidate is transformable iff ALL of:
  (a) B-original adjudicates to gold B (>= 1 valid semantic obligation;
      no outcome-changing missing-information judgment);
  (b) B-original contains EXACTLY ONE valid semantic obligation O*
      (for a clean paired causal reading: same obligation, full evidence
      -> B; obligation evidence deleted -> A; sufficiency evidence
      deleted -> C);
  (c) O* has at least one candidate O-SPAN and at least one candidate
      S-SPAN as defined below;
  (d) the title does NOT independently license O* (see title rule);
  (e) post-deletion naturalness is achievable per the dual-adjudicated
      acceptability check (below).
Otherwise: NOT_TRANSFORMABLE -> deterministic replacement.
```

## 4. Span roles + deletion-only transformation units (candidate)

```text
Two distinct, non-overlapping span roles in the ORIGINAL B-original:

  O-SPAN: obligation-licensing span
    a maximal body span that independently licenses O* (deleting it
    removes the valid obligation).

  S-SPAN: sufficiency-supplying span
    a body span that supplies trigger / domain / state-space /
    API-contract information whose removal could leave O* valid but
    boundary-blocked (deleting it is expected to yield C).

Variants are produced independently from the SAME B-original:
  A-variant = ORIGINAL - O-SPAN
  C-variant = ORIGINAL - S-SPAN
NOT a B -> A -> C chain.

If O-SPAN and S-SPAN cannot both be distinct and non-overlapping
(e.g., proposal + contract live in one unit), the seed is
NOT_TRANSFORMABLE.

Deletion units (frozen):
  complete sentence
  OR complete Markdown list item
  OR complete standalone paragraph
  (minimal complete structural unit; NO clause-level deletion unless a
  separate clause-segmentation rule is frozen — candidate: clause
  deletion is NOT permitted).
```

## Title rule (candidate; P0-B3)

```text
If the title independently licenses O* (e.g., "Add Len() to CQueue"),
the seed is NOT A-transformable under body-only deletion and is
EXCLUDED. Title is never deleted or rewritten.
If the title is descriptive-only (e.g., "Potential issue with ...") and
O* is licensed only in the body, the seed may be transformable.
```

## 5/6. A-variant and C-variant validity criteria (candidate)

```text
A-variant: independent re-adjudication yields A (zero valid obligations,
  no unresolved candidate). Any other class -> seed excluded.
C-variant: independent re-adjudication yields C (>= 1 determinately
  qualifying label, C precedence). Any other class -> seed excluded.
```

## 7. Independent re-adjudication (candidate)

```text
Full adjudicator protocol (two independent adjudicators on 100%; third-
adjudicator consensus resolution; kappa descriptive) applied to
B-original, A-variant, and C-variant of every seed.

Post-deletion naturalness / no-dangling-structure acceptability is itself
DUAL-ADJUDICATED and recorded; failure -> NOT_TRANSFORMABLE; text is
NEVER repaired.
```

## 8. Deterministic span-selection total function (candidate; P0-B4)

```text
For each mechanically acquired seed candidate:
  1. adjudicate B-original;
  2. require exactly one valid obligation O* (else NOT_TRANSFORMABLE);
  3. mark EVERY candidate O-SPAN (body spans that independently license
     O*);
  4. mark EVERY candidate S-SPAN (body spans whose removal could leave
     O* valid but boundary-blocked);
  5. spans are EXACT BYTE RANGES in the original body; no title edit; no
     added or rephrased text;
  6. enumerate candidate pairs (O_start, O_end, S_start, S_end) in
     lexicographic byte-offset order;
     for each pair:
       A' = original - O-SPAN
       C' = original - S-SPAN
       independently adjudicate A' and C';
     take the FIRST pair satisfying:
       original = B
       A' = A
       C' = C
       post-deletion text acceptable
       O/S non-overlapping
  7. if no pair satisfies: NOT_TRANSFORMABLE.

The choice of span is a mechanical enumeration, not a researcher's
selection of "which clause deletes best".

Deterministic seed replacement / scan order:
  fixed source order frozen BEFORE construction; on any failed seed
  (not gold B, not transformable, or any variant failing its target
  class), proceed to the next candidate in the frozen scan order; NO
  post-hoc substitution based on observed quality or class balance.

Selection (fixed):
  take the FIRST 4 valid seed triplets per domain in the frozen
  within-domain source order.
```

## 9. Quota-failure terminal (pre-locked by master; candidate)

```text
If fewer than 36 independently valid B -> A -> C seed triplets can be
obtained under the frozen construction function (i.e., any domain yields
fewer than 4 valid triplets):
  HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE
Deletion/transformation rules may NOT be relaxed after observing results
to reach the quota.
```

## 10. Prohibition (frozen)

```text
Mechanical deletion only: no added text, no rephrasing, no semantic
rewriting, no "polishing" of any variant.
```

## Additional frozen-boundary items (candidate)

```text
model-blind             : no model outputs during construction or
                          adjudication
gold-first              : Dataset B gold frozen (with per-variant
                          transformation diffs and hashes) before any
                          model output
statistical treatment   : by SEED CLUSTER (3 variants not fully
                          independent workloads); descriptive reporting
records                 : SEED-MANIFEST / TRANSFORMATION-MANIFEST
                          (per-variant deletion diffs) / adjudication
                          records / freeze, all with SHA-256
source universe         : dataset-b/SOURCE-UNIVERSE-AUDIT.md (SHA
                          0004B844C100B38AB7A016572792B5E08EEABC005D0C8ADBC85546B8E29B4020)
                          dataset-b/SOURCE-UNIVERSE-RAW.json (SHA
                          1E01B71795CD86FADC5D57462859956D7EF6DAAC057DADF25FFB84C40A690121)
```

## Stage boundary

```text
This protocol, once frozen (AFTER the Dataset A protocol freeze),
authorizes ONLY Dataset B seed acquisition / transformation and its gold
adjudication. It does NOT authorize:
  Dataset A work
  model runs
  semantic capability / implementation work
```

## Stop condition

```text
Stop for protocol-owner review BEFORE seed acquisition. This draft is NOT
frozen; Dataset B seed acquisition is NOT AUTHORIZED. Dataset B cannot
freeze before DATASET-A-PROTOCOL is frozen.
```
