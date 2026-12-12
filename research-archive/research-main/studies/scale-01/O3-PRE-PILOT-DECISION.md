# O3 — WP7 spend decision before WP6

Registered 2026-11-30 before any experimental provider calls or pilot data.
This additive decision retains the O2 termination of WP5 and the existing
WP6 comparison with T0. It adds one WP7 spending condition. The 36-slot
WP6 design, sealed tasks, evaluation, and cumulative 250 million reported
token cap are unchanged.

## WP7 admission

**Run WP7 only when N has strictly lower S4 tokens per correct completion
than both T0 and T1 in WP6.** Parity or higher cost against T1 stops WP7.
There is no reduced two-scale or C1-only fallback. A pilot can justify
spending but cannot establish H1, H2, C1 or C2.

Use the six registered S4 slots per arm (three pilot tasks × two repetitions).
For each arm, sum the provider-reported total tokens for all its S4 slots,
including failed candidates, timeouts and observation-limit stops. Divide
by the count of slots that satisfy the independent correctness criterion.
Cached input remains in the reported total. Reasoning is counted once.
For two arms with positive correct counts, compare exact integer products
`tokens_N × correct_comparator < tokens_comparator × correct_N`.
No rounding, coverage filtering, or choice of a favorable task subset.

An incomplete schedule, unresolved infrastructure outcome or unknown usage
gives no WP7 authorization. With a complete auditable schedule, zero correct
N gives STOP. Zero correct in either comparator makes its cost undefined
and leaves WP7 ineligible. Report all per-arm success and token totals.
If both comparisons pass, the existing power, budget and registration
requirements still apply. In H8/WP6 registration bind this file by hash and
record the rule before the first provider request. Record both comparisons
in the WP6 result before any WP7 registration. A WP6 PASS used for WP7
admission must document the O3 decision together with the other requirements.

## Required WP6 registration limitation

Limit interpretation to **agent cost in highly repetitive codebases**.
In H5-v2, all three arms exceeded the 150,000-token ceiling on some S3/S4
cross-site or localization cells under the registered exhaustive-read
templates. Each affected cell stopped at its first exceeding reply. Those
totals are censored and the tokens needed to complete the cells are unknown.
S4's median same-name definition count was 8 versus 1 in DVC. Its median
matching-line count was 40 versus 3. The external check established a noise
floor and the registered audit found many exact eightfold patterns
consistent with template copies.

Avoid attributing future arm differences to intrinsic interface economy
without evidence. Models' ability to identify and skip duplicate code is one
plausible driver. The H5 dry-runs include no duplicate-removal counterfactual
and no model navigation, so they cannot apportion cost between repeated
content and interface behavior. Use the available WP6 tool records to
describe repeated discovery and reading if those records support the
distinction. Keep any mechanism attribution descriptive.

## WP2 recovery status

The original sealed delivery remains unavailable to this executor. The
reported executor hostname did not resolve from Windows or WSL. Its evidence
directory is absent in local WSL, and neither search determined whether the
original machine has been retired. Treat the archive as unlocated. H3's
180-cell replay, the H4 reassessment and H8 remain blocked.
Verify any recovered copy against [the exact delivery seal](WP2-DELIVERY-SEAL.json)
before opening it in the controlled execution environment.

If recovery later establishes that the exact archive is irretrievable, close
the current execution path with its evidence preserved. Any new author
delivery must start a separate blinded WP2 and establish a new seal and draw
before qualification. A new package cannot substitute for the original
under its existing hash.
