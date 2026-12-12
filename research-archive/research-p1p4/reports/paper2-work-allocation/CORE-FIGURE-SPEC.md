# Core figure specification

## Goal

One two-lane figure understandable in under 30 seconds. It must distinguish a **process result** from a **correctness boundary**.

## Upper panel: paired workflow timelines

- **Left — Strong text workflow:** model → inspect → caller edit → caller edit → check → propagation edit → … → median stable mechanical closure at request 18 → median 5 requests remain.
- **Right — Mechanical offload:** model → inspect → `CHANGE_SIGNATURE` → deterministic propagation → semantic body work → checks → median stable mechanical closure at request 12 → median 10.5 requests remain.
- Use the same horizontal request scale. Color mechanical work blue, semantic work amber, verification gray. The operator is a system-owned blue block, not a model reasoning block.

## Lower panel: separated result strips

**PROCESS / MECHANISM OBSERVED:** mechanical edits 5.5→1; closure 18→12; remaining requests 5→10.5.

**UTILITY / BOUNDED:** final correct 4/24→6/24; developmental utility **not established**. Safety: no observed qualifying regression.

No connecting arrow may imply that additional headroom caused correctness improvement. Cost numbers remain outside the central visual or appear as a small directional annotation.

Accessibility: redundant labels plus color, no red/green-only contrast, vector output later, minimum final-font size 8 pt.
