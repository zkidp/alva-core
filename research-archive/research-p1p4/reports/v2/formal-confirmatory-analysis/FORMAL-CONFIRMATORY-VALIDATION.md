# Validation Report

## Overall Assessment: Ready to share as frozen evidence (`PASS`)

The validation PASS applies to evidence integrity and reproducibility; it does not mean that each study passed. The independent validator reconstructed all task-level estimands from the frozen 2,448 session dispositions, checked exact formal membership, recomputed the four primary t tests, checked the 432 SS3 integration groups and safety events, and confirmed that no threshold was substituted.

## Methodology Review

The population, task grain, arm aggregation, SESOI boundaries, alpha levels, provider-token definition, and SS3 interleaving weights match the operative preregistrations and inherited exact endpoint rules. All scheduled formal tasks are retained.

## Issues Found

1. **High — SS1 final PASS cannot be established.** The frozen result schema has no frozen numerator/denominator for the invalid/rejected-mutation-rate safety sentinel. The two co-primary tests pass, but the required no-safety-failure condition remains unevaluable.
2. **Medium — SS2 unnecessary-site safety sentinel is unevaluable.** The frozen result schema contains no unnecessary-site counts or frozen post-outcome extractor. This does not alter SS2's primary FAIL.

## Calculation Spot-Checks

- SS1 correctness and token co-primary statistics: independently recomputed (`True`).
- SS2 R−S primary and S−P representation estimate: independently recomputed (`True`).
- SS3 A−G primary, 432 integration groups, and direct safety events: independently recomputed (`True`).

## Visualization Review

No visualization is used for a confirmatory decision; exact values, bounds, p-values, and task-level records are provided directly.

## Suggested Improvements

1. For any future execution, freeze explicit SS1 invalid/rejected-mutation and SS2 unnecessary-site fields plus their denominators before outcomes are observed. Do not retrofit them into this completed execution.

## Required Caveats for Stakeholders

- SS1 has a statistical co-primary PASS but a final study HOLD, not a study PASS.
- SS2 and SS3 fail their confirmatory primary hypotheses.
- Validation status PASS means the frozen computation reproduced; it does not override study dispositions.

## Incomplete Handoff Blockers

- Computational freeze blockers: `[]`.
- Scientific decision blocker: SS1 safety-rate sentinel not evaluable from frozen evidence.
