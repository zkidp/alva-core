# Paper 1 V1 — Figure 1 Specification

**Record:** `E5_PAPER1_V1_FIGURE1_SPEC_01`  
**Evidence status:** METHODOLOGICAL SYNTHESIS with POST-CONFIRMATORY / EXPLORATORY E5 overlays.

## Purpose

Figure 1 communicates the paper's contribution before the reader reaches the ALVA forensic detail: an observed arm contrast is not automatically an affordance-level treatment effect. Treatment delivery must survive a sequence of checks, and even a fully delivered treatment still requires the remaining assumptions of causal identification.

## Layout

Use a horizontal seven-node chain with two visibly separated regions:

```text
DELIVERY VALIDITY

Tool exposed
  -> Agent attempts
  -> Executor accepts
  -> Intended semantic transition occurs
  -> Treatment is realized
  -> Treatment aligns with evaluated obligation

                                  | necessary, not sufficient boundary |

OUTCOME / CAUSAL IDENTIFICATION

                                  -> Outcome / recorded interaction burden observed
                                  -> affordance-level attribution eligible only if
                                     remaining identification assumptions also hold
```

The boundary after obligation alignment must state: **Passing delivery validity does not prove causality.**

## Family overlays

Render three aligned lanes beneath the chain.

The lanes are family-level summaries. The caption or legend must state that treatment state is assigned at the finest varying unit (normally invocation or session), so a family may contain more than one state; specifically, `set_effect` contains State B non-adoption sessions and State C realized/partially aligned sessions.

### `migrate_signature`

- Exposure: PASS.
- Attempt: 120/120 HYBRID sessions.
- Executor / intended transition: STOP marker.
- Canonical evidence: 0 accepted / 60 rejected.
- Outcome annotation: family `Delta = +0.0583`, deployed-interface contrast only.
- Interpretation label: **semantic-affordance attribution ineligible**.

### `set_effect`

- Exposure, execution, and realized treatment: PASS when adopted.
- Alignment: PARTIAL marker; direct coverage is OBL-001, not the complete mixed-task obligation set.
- Outcome annotation: `Delta_OBL001 = Delta_OBL002 = Delta_OBL003 = Psi = 0`, permutation `p = 1`.
- Interpretation label: **bounded interpretable null; no hidden obligation-level benefit**.

### `rename_entity`

- Exposure, execution, realized treatment, and alignment: PASS.
- Correctness: TEXT 120/120; HYBRID 120/120.
- Recorded interaction burden: paired median total tokens `-10,799`, authoritative relative reduction 14.4%; fewer turns, checks, and writes.
- Interpretation label: **affordance-level interpretation eligible within the ceiling task pool; causality still depends on the experimental design**.

## Visual grammar

- Solid connectors: passed/observed chain links.
- Stop marker: mechanical non-delivery.
- Half-filled or split alignment marker: partial obligation coverage.
- Thin vertical divider between delivery validity and outcome/identification.
- Do not use a green end state labeled “causal.” The terminal state is “eligible for affordance-level interpretation.”
- Use identical outcome-node geometry for all families so visual prominence does not imply superiority.
- Put evidence-status labels in the legend: CONFIRMATORY outcome; POST-CONFIRMATORY treatment audit; METHODOLOGICAL interpretation rule.

## Accessibility

The rendered figure must remain intelligible in grayscale. Pair color with symbols and text: PASS check, PARTIAL split circle, STOP cross. Alt text should state that the three E5 families break or pass the delivery chain at different positions and consequently permit different interpretations of their observed contrasts.

## Final caption

**Figure 1 — From tool exposure to interpretable treatment.** Agent-tool exposure and attempted invocation do not establish that the intended semantic intervention was delivered. The delivery-validity chain requires executor acceptance, the intended semantic transition, realized treatment, and alignment with the evaluated obligation. E5's post-confirmatory audit placed `migrate_signature` at mechanical non-delivery (60/60 canonical calls rejected), `set_effect` at realized but partial alignment with zero obligation-level arm deltas, and `rename_entity` at delivered and aligned treatment with equal ceiling correctness and lower recorded interaction burden. Passing this chain is necessary, not sufficient, for causal attribution: it makes affordance-level interpretation eligible but does not replace the remaining identification assumptions.
