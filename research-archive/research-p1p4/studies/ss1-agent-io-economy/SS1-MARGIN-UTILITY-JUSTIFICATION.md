# SS1 Correctness-Margin Utility Justification

## Decision context

SS1 tests an economy-only interface change. Compact is not intended to add task
capability, so correctness loss is acceptable only as a small bounded tradeoff
for a material reduction in model-visible interaction. The margin is therefore
set from deployment utility before task authoring, not selected from observed
SS1 outcomes or chosen solely because a power curve crosses 0.80.

## Utility anchors

- A ten-point absolute loss means roughly one additional failed task in every
  ten and is unacceptable for an interface-efficiency claim.
- A five-point loss is the preferred stringent boundary, but it represents the
  aspirational region rather than the maximum tolerable degradation for a
  developer-preview interface.
- A 7.5-point loss means at most roughly one additional failure per 13.3 tasks.
  This is the maximum tolerable boundary for considering a substantial token
  saving deployable in the scoped, human-supervised developer-preview setting.

The selected `M = 0.075` is therefore an upper harm bound, not an expected
effect and not a claim that a 7.5-point loss is harmless. Results near that
boundary would warrant a MIXED product decision even if the formal
non-inferiority test passed; the confirmatory statistical label and deployment
recommendation are reported separately.

## Independence from power

The three utility anchors were specified as candidate margins before the
simulation. Simulation is used to decide whether a study at the selected
utility boundary is feasible, not to redefine the boundary. The 0.10 margin is
rejected on utility grounds despite its higher power. The 0.05 margin remains a
sensitivity result. The 0.075 choice must be explicitly accepted at reviewer
gate before task authoring and cannot be relaxed after pilot or formal outcomes.
