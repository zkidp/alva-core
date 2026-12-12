# Formal Harness Repair 01

Status: `PROOF_PASS`

Repair 01 classifies the frozen HTTP 400 as a provider-compatibility / budget-boundary harness defect. It is a prospective execution repair made after FORMAL started and before FORMAL completion. It changes no scientific design element.

## Mechanical proof A–H

- A — PASS: the 24 successful responses account for 6,780 output tokens, leaving `32,768 - 6,780 = 25,988`.
- B — PASS: they account for 119,997 provider total tokens, leaving `120,000 - 119,997 = 3`.
- C — PASS: the old constructor's effective next-request cap is `min(25,988, 3) = 3`.
- D — PASS: the preserved provider response says `max_output_tokens` must be at least 16; its SHA256 is `753852bef561d340d0d221517afb5203e29bdd51c6c48f17129902b89e3d035c`.
- E — PASS: a provider-legal next request cannot fit both frozen constraints.
- F — PASS: raising the cap to 16 would grant 13 tokens beyond the effective cap.
- G — PASS: requests 1–24 and their tool effects are already evaluated evidence, so replaying them would violate exactly-once semantics.
- H — PASS: request admission does not implicate task, treatment, population, verifier, endpoint, SESOI, statistics, or hypothesis.

The repaired guard computes `min(remaining_output_budget, remaining_total_token_budget)`. A positive value below the frozen provider minimum 16 makes no provider call and terminates as `SESSION_BUDGET_EXHAUSTED`, reason `PROVIDER_MINIMUM_UNREACHABLE_WITHIN_FROZEN_BUDGET`, with the binding constraint recorded. Verification and scoring remain separate: the existing session path runs the unchanged verifier after any non-fatal conversation termination and derives outcome only from that verifier. Thus the guard neither marks the task complete nor converts a verifier failure to a pass.

Historical evidence remains immutable. The affected session will receive an explicit additive supersession and zero new model calls.
