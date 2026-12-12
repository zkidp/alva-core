# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — DATASET B QUOTA-FAILURE TERMINAL

```text
status        : HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE (triggered)
date          : 2026-08-25
branch        : codex/evidence-gated-task-sufficiency-00
protocol      : DATASET-B-PROTOCOL.md (frozen)
                committed FA62CDA9D985005AEC0045FFB02DB8AD1987607982CA11F8810E68ED7DAE1A36
pre-locked by : master protocol (PROTOCOL.md / PROTOCOL-FREEZE.md)
```

## Frozen requirement

```text
DATASET-B-PROTOCOL.md §1:
  exact n = 36 seeds (9 domains x 4 valid seed triplets/domain);
  36 x 3 = 108 challenge instances (A=36, B=36, C=36).

§2:
  A 24-repo frame per domain is intentionally wider than Dataset A's
  12-repo frame; if 4 valid triplets per domain cannot be obtained under the
  frozen function, the PRE-LOCKED quota HOLD fires. The universe is NEVER
  expanded or relaxed after observing results.

§8 (selection):
  take the FIRST 4 valid seed triplets per domain in the frozen
  within-domain source order.

§9 (quota-failure terminal):
  If fewer than 36 independently valid B -> A -> C seed triplets can be
  obtained under the frozen construction function (i.e., any domain yields
  fewer than 4 valid triplets):
    HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE
  Deletion/transformation rules may NOT be relaxed after observing results
  to reach the quota.
```

## Configuration arithmetic (decision-independent upper bound)

```text
configuration prefilter candidates (frozen; PREFILTER-MANIFEST.json
committed 087558AF4F836DAB6AA26E83BE5A4CD1DB78E8C4D797ACCA9A24F7B3B2BE964B):
  B055, B056, B059, B062
  n = 4

Definitely TITLE_LICENSES_O (title ALONE states the same frozen O*;
no substantive dispute):
  B059 — title "Add syntax for hexadecimal floating point values";
         O* = TOML should add hexadecimal floating-point literal syntax
  B062 — title "Singleton resolvers that return error during resolution
         should not cache the concrete instance";
         O* = must not cache the failed instance

Therefore configuration survivors after the title gate:
  upper bound = 4 - 2 = 2

Every later gate is monotone non-increasing (can only remove candidates,
never add):
  O-SPAN existence -> S-SPAN existence -> valid O/S pair ->
  naturalness -> independent A/C re-adjudication -> first-4 selection

Therefore valid-triplet upper bound for configuration:
  <= 2  <  4 = required quota
```

The quota is mathematically unreachable for the configuration domain. The
terminal fires before any O-SPAN/S-SPAN execution; no further construction
stage can increase the count.

## Terminal

```text
HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE

universe expansion            : PROHIBITED
transformation-rule relaxation: PROHIBITED
post-hoc substitution         : PROHIBITED

O-SPAN / S-SPAN marking       : NOT AUTHORIZED (not executed)
O/S pair enumeration          : NOT AUTHORIZED
A/C construction              : NOT AUTHORIZED
naturalness                   : NOT AUTHORIZED
first-4-per-domain selection  : NOT AUTHORIZED
MODEL-MANIFEST / PROMPT-REGISTRY / ANALYSIS-PLAN : NOT AUTHORIZED
model runs                    : NOT AUTHORIZED
```

## Scope notes

- The title-license aggregate 17/49 is NOT yet fully accepted as a semantic
  count (see TITLE-LICENSE-ERRATUM.md). Resolving that erratum can change the
  descriptive count (e.g., to 16/50), but cannot change the configuration
  upper-bound argument above, which rests only on B059 and B062.
- Observed configuration survivors in the frozen title-license records are
  already only 1 (B056); the decision-independent upper bound is 2. Both are
  below the required quota of 4.
- This is a fail-closed outcome of the prospectively frozen protocol: the
  pre-locked quota HOLD fired without universe expansion, rule relaxation, or
  post-hoc substitution.

## Provenance pins

```text
prefilter manifest (66 candidates) : 087558AF4F836DAB6AA26E83BE5A4CD1DB78E8C4D797ACCA9A24F7B3B2BE964B
title-license records              : 0BE9A77BF547A187A9C5A7C1DA2EA513DFF0E48C6812F2AD72F527D4AC06A43F
title-license freeze               : F5E86689AE92319E75E925BE261B9C28CD3059E9630BA3352F6D040477600EAB
Dataset B protocol                 : FA62CDA9D985005AEC0045FFB02DB8AD1987607982CA11F8810E68ED7DAE1A36
```
