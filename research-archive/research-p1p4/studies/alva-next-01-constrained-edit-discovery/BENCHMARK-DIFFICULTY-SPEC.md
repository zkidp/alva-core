# Baseline difficulty calibration

The calibration pool contains 32 fresh source-maintenance tasks: four
predeclared regimes (`D1`--`D4`), eight tasks per regime, four task families,
and eight program/change-family labels. Regimes increase legitimate program
evolution burden through dependency depth, module count, simultaneously
changed public constraints, and hidden edge-case coverage. Tools, diagnostics,
model budget, and task clarity are unchanged.

Only aggregate regime outcomes may select a regime. Individual tasks are never
selected, removed, or reused for future treatment evaluation. A usable regime
must have baseline `FINAL_CORRECT` in `[0.40, 0.70]`, no family dominance,
diverse failures, remaining repair opportunity, and no infrastructure or
pathological-prompt dominance. Future evaluation tasks must be generated fresh
after selection.

