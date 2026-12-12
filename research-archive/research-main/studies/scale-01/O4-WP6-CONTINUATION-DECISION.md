# O4 — One prospective continuation of SCALE-01 WP6

Registered on 2026-12-01 (Australia/Brisbane) from the public freeze, schedule,
and aggregate termination record, before opening the private execution archive
or reviewing results by arm. WP6 stopped at slot 27 after an HTTP 402 with
unknown usage. The original `CLOSED_INCOMPLETE` result and O3's
`INELIGIBLE` decision apply to the original attempt and remain immutable.

## Fixed inputs

| Input | SHA-256 |
| --- | --- |
| WP6 registration | `1d9e8ab1a2afb2c6f174742ede64ace31359daf6793d041d5806dd6a8a83750a` |
| WP6 schedule | `6127c990f6f750765c55514c5ef6f12250dd816b9bba35500260b8204fe9c47a` |
| WP6 first-request hashes | `6c7fce529cec40d82728ae9c8f9e755fd7f93292b68f8d2b4f2bed2de7d52d0e` |
| Original public result | `3c8120a31f6df98a11af6caf3eb05f199d9a9105b52f5642f538f3fbc11aab0f` |
| Original private execution archive | `9021a44f4e0e38340f01b22e95b8df43afc3b228d39485a71ad574f0a6f487ce` |
| Original private slot receipts | `621a3b39dc3cc158a25debfed1a2a07da9eb3d68b3fe7bacb5605a8bac49ea9d` |
| O3 decision | `6a0c049244d1571ecc1f63ce66fb4ada209df6e33eb2511c26c9890a9cb2d98e` |
| Original Linux compiler | `c0af9057233c76adfbe5eafd54aae78c6478f6af4486ae68ea6598c642e38915` |

The WP6 registration binds runner commit
`e817bff3740d36af14d64111c81b732c8bc8b4ae` and the original H3 service,
task and verifier bytes, prompt, schemas, tokenizer, evaluator, runtime and
limits. Use the same Linux executor and these exact bytes. A separate O4
entry may select the schedule suffix, enforce admission, and write new
receipts. Its source and dry-run evidence must be committed and pushed
before the first continuation POST. It must exercise the original scheduler,
tool service, evaluator and request construction, with no treatment or
budget changes. The original registration and runner files stay frozen.

## Admission

1. **Provider evidence.** Identify the unique unresolved WP6 attempt using
   the frozen registration, request and response hashes, ledger ID and
   attempt ordinal, and the executor's UTC time bounds. Reconcile it against
   a DeepSeek usage export, billing record, or written provider confirmation
   that identifies the attempt and establishes zero reported tokens.
   A zero monetary charge, an empty search result, an aggregate with no
   matching identifier, and HTTP 402 alone are insufficient. Archive the
   provider evidence privately and bind its SHA-256. An ambiguous or missing
   match leaves the ledger locked; record `HOLD_O4_USAGE_UNVERIFIED`.
2. **Same ledger.** Preserve the original terminal ledger snapshot and
   archive. Under an exclusive transaction on the existing live ledger,
   settle only the exactly matched unknown attempt, with evidence provenance.
   Verify identity, path hash, previous state, request and response hashes,
   unchanged settled history, and the retained balance. Write an additive
   settlement receipt with before/after digests. No reset, new study ledger
   or inferred zero is permitted. Reconcile all original charges and reserve
   against the existing 250,000,000-token cap.
3. **Same model.** The original accepted responses were checked for returned
   `model == deepseek-flash`. Require this exact returned ID on every
   continuation response. Preserve available response ID and version metadata
   with the private receipts. Separately bind dated, version-specific provider
   evidence that the alias resolves to the registration's
   `DeepSeek-V4.1-Flash-1017` for the original and continuation periods.
   Equality of the alias or a generic family display name alone cannot
   establish version continuity. Missing or conflicting evidence prevents
   launch or subsequent combination, as applicable. A mismatch during the
   suffix stops further scheduling and makes the combined result ineligible.
4. **Funding.** Push this decision before funding. Before launch, verify
   available credit on the same account sufficient to cover at least
   10,000,000 tokens at the highest applicable Flash token rate. Archive the
   balance and tariff evidence privately. This floor allows headroom over
   the planning estimate and does not guarantee a complete wave. It neither
   increases the study cap nor authorizes an automatic payment.

Archive and reconcile only the request and account evidence needed to satisfy
these gates. Keep arm-level results closed until the continuation reaches a
terminal disposition.

## Suffix and stop rule

- Retain slots 1–26 as the only operative prefix. Start slot 27
  (`S4 / D05 / N / repeat 2`) from the original input in a fresh session and
  workspace, without transferring dialogue or candidate state. Check the
  canonical first request against the original slot 27 hash before sending.
  Check the same binding for every new slot before its first POST.
- Run slots 27–36 exactly once, in the original order, with concurrency one.
  No other slots, automatic retry, replacement task or alternative model are
  authorized. A new infrastructure fault or unresolved usage in this suffix
  ends the combined attempt as `CLOSED_INCOMPLETE`; there is no second
  continuation. Ordinary candidate failure keeps its recorded disposition.
- Keep the original slot 27 attempt and all charges in the global ledger,
  including charges incurred before the 402. In O3's analysis rows only, use
  the fresh slot 27 row in place of the interrupted row. Do not transfer the
  interrupted trajectory's tokens to the fresh O3 row. Report the excluded
  original-attempt charges separately and reconcile the complete ledger.
- Write a new hash-bound 36-row receipt view only after the suffix closes,
  combining the unchanged prefix with the suffix in the exact original
  order. Require all slots, known and reconciled usage, and valid independent
  correctness receipts. A terminal HOLD or incomplete suffix yields no O3
  comparison. Recompute O3 using the frozen evaluator from the resulting
  view and preserve both source receipt sets and the merge manifest.

O3 still compares the six S4 slots per arm and evaluates only eligibility to
spend on WP7. If the continuation runs, report the funding interruption,
discarded attempt and time between the two segments. The scope is agent cost
in highly repetitive codebases. WP7 remains unstarted and its existing power,
budget and registration gates still apply.
