# O4a — Finite WP6 decision after the funding interruption

Registered on 2026-12-01 (Brisbane) before opening the 26 operative
slot outcomes by arm. Use the exact O4-bound freeze, schedule and original
receipts. Slots 1–26 are operative. Keep the interrupted slot and its charges
in custody and in the study ledger. Its partial result does not enter O3.

## Zero-model decision

Apply the O3 strict cost-per-correct comparisons to every possible completion
of the missing S4 slots. For each arm, enumerate zero through all missing
successes. Use integer total-token endpoints independently of success so the
range safely includes all admissible completions. Each missing slot has
lower bound 0. The upper bound is 3,114,111, derived from the frozen
2,000,000-token observation threshold minus one, plus the final request's
1,048,576 input and 65,536 output reservation. A provider reservation
overrun is an infrastructure failure and cannot enter a complete O3 result.
Treat zero correct N as STOP and a zero correct comparator as ineligible.

- **BOUND_STOP** if no allowed completion passes both comparisons. Close
  the study without further model runs. The original realized O3 remains
  incomplete.
- **BOUND_PASS** if every allowed completion passes both comparisons. The
  cost screen is robust to the missing slots, so skip the paid completion.
  Any WP7 proposal must still satisfy the existing power, budget and
  registration prerequisites. BOUND_PASS is not a completed O3 result
  or itself a WP7 launch authorization.
- **BOUND_UNDETERMINED** if some allowed completions pass and others do not.
  Only this branch can use the single O4 continuation. If the conditions
  below cannot be satisfied, report CLOSED_INCOMPLETE and retain the
  inconclusive scientific disposition. No second continuation or top-up.

## Conditional continuation

Replace O4's conservative 10-million-token funding floor with a maximum
of CNY 10 in new WP6 spend, using the existing balance only. Before
launch, verify the usable API balance and its applicable restrictions.
Before every POST, reserve a worst-case charge against the lesser of
that opening balance and CNY 10, using the frozen request bounds and
applicable rates. No request without a sufficient reservation. Settle
against verifiable usage and applicable rates, or retain an evidenced
charge upper bound. If the provider can charge beyond the verified bounds,
or remaining usable funds cannot be verified, do not launch. This is a
client-side admission rule; no provider-side hard spend cap has been shown.

The original interrupted request may be reconciled to an evidenced nonzero
count. Account totals of 10,633,414 tokens and 412 requests imply an
815-token residual against the 411 settled attempts only if the billing
window, account/key scope, and inclusion of this attempt are verified.
Archive the underlying provider export or confirmation. Otherwise the
request remains unresolved for exact usage. An operator may record the full
original request reservation as a conservative budget debit if the bound
and attribution are verified. Label it as a debit bound, preserve the actual
usage as unknown, and retain before/after ledger checks and provenance.
The original interrupted attempt is excluded from O3 under either method.

All other O4 continuation conditions apply. In particular, verify the
versioned Flash mapping, preserve the frozen treatment and first-request
hashes, and allow at most one attempt at slots 27–36 in the frozen order.
Any infrastructure fault or exhausted funding guard ends this wave as
CLOSED_INCOMPLETE. A completed cost-screen PASS permits consideration of
one WP7 wave within an additional CNY 20 limit, subject to the existing
WP7 prerequisites and a verifiable monetary admission guard. No automatic
WP7 launch from the sensitivity check.
