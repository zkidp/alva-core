# RQ2 Failure-Trajectory Analysis

Status: `EXPLORATORY / POST-HOC`

## Population and result concentration

The analysis codes the complete formal R/S population for the two concentration strata: 12 tasks per stratum, three replicates, and two arms (`144` sessions). R failed in `49/72` R sessions: `33/36` in S02 and `16/36` in S07. The paired S session passed in all 49 cases. The same-stratum success controls comprise the remaining `23` R successes and their `23` paired S sessions.

Every R failure was compiler/project-check valid and passed the frozen structural predicates. Every one failed only the behavioral predicate. Forty-eight terminated `COMPLETED`; one was `MODEL_DECLARED_COMPLETE`; none ended through budget exhaustion. The failure concentration is therefore post-construction rather than a compiler-closure or resource-stop concentration.

## Earliest observable divergence

The first discriminating event is normally the first accepted edit. In the `49` R failures, the first edited path was `src/app.alva` in `32`, `src/logic.alva` in `13`, and `alva.toml` in `4`. In the `23` R success controls, it was `src/logic.alva` in `20` and `src/app.alva` in `3`. All `72` corresponding S successes began in `src/logic.alva`.

The common final-source pattern in both S02 and S07 is coded conservatively as `OTHER_OBSERVABLE_PATTERN: TRANSITIVE_PARAMETER_THREADING`. In all `49` R failures, the repair extended a new parameter through an upstream `app.run`/dependent-function path. The corresponding S trajectory repaired the direct caller without this upstream threading. The pattern is present in `49/49` R failures, `0/23` R success controls, and `0/72` S success sessions in the same strata.

This is a discriminating observable pattern, not a finding of unnecessary editing. The frozen Repair Closure fidelity evidence treats the touched sites as mechanically affected and the formal evidence has no independent unnecessary-site ground truth. Accordingly, `OVER_PROPAGATION` and `UNNECESSARY_SITE_EDIT` remain unassigned.

## Repair-closure delivery and use

- The R closure is embedded in the initial model-visible input. There is no separate “inspect closure” action, so attention to or reading of the closure is not separately observable.
- In the failures, edits mechanically touch the closure-enumerated module path. That is evidence of site use, not of a cognitive reason for choosing it.
- The R/S divergence changes edit target and order. R failures most often edit `app` then `logic` (`32/49`); S repairs begin in `logic` (`49/49` matched failures, and `72/72` across all same-stratum S successes).
- Additional compiler loops are not the dominant signature. R failures record one model-directed check in `46/49` cases and two in `3/49`; all final states compile.
- One S07 failure records an exact edit reversal. It is an isolated secondary pattern (`1/49`), not the explanation for the concentration.

## Answers to the frozen questions

1. **Where do R and S first diverge?** At mutation selection/shape: R failure trajectories commonly begin on the upstream application path or manifest, while S begins at the direct caller.
2. **Was R-only information used?** Delivery is certain and site-aligned action is observable; viewing/attention is not separately measurable. The information coincides with a different propagation path, but causation is not established.
3. **Common S02/S07 pattern?** Yes. All 49 failures share transitive parameter threading, finish compiler-valid and structurally valid, and remain behaviorally wrong.
4. **R-specific behavior absent from paired S?** Yes: the transitive threading pattern occurs in all 49 R failures and none of their paired S counterparts.
5. **Observable failure phase?** `PROPAGATION / VERIFICATION`: construction closes, but the resulting behavior does not.

## Bounded interpretation

`HIGH-CONFIDENCE OBSERVATION`: R's negative effect is concentrated in compiler-valid, structurally valid, behaviorally failing trajectories in S02/S07.

`DESCRIPTIVE PATTERN`: transitive parameter threading distinguishes every selected R failure from both R success controls and S successes in these strata.

`PLAUSIBLE HYPOTHESIS`: enumerating the full affected-site closure may have encouraged a broader parameter-propagation strategy that preserved local structure but implemented the wrong end-to-end behavior.

`UNSUPPORTED EXPLANATION`: information overload, confusion, cognitive burden, or unnecessary edits. None is directly measured by the frozen evidence.
