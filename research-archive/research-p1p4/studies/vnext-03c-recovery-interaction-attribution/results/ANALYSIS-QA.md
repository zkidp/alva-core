# Validation report

## Overall assessment: Share with caveats

The outcome and accounting are ready for this developmental product decision.
They are not independent confirmatory evidence or native transaction-safety
evidence. No unresolved data or execution blocker remains.

## Methodology review

Fixed population: all 54 candidate/interleaving pairs derived from the 18
previously used S06/S07 tasks. No case selection after outcomes. Identical
first request bytes within every pair; only the continuation limit differs.
Arm-first order fixed and balanced; models are sampled separately. Task-paired
scores average the three schedules, avoiding 54-task pseudo-replication.
Both arms are instructed to re-inspect and have separate read/edit calls, so
the scope is that tool protocol, not all possible one-shot recovery strategies.

## Calculation checks

- Joint endpoint: replayed all 108 final projects; exact verifier equality.
- First mutation: reconstructed from state-changing tool events and replay;
  SINGLE never mutates, ITERATIVE first mutates at response 2 in all 54.
- Request lineage: every request reconstructed from initial history and actual
  tool results; no added evaluator feedback. 54 identical first-request pairs.
- Accounting: 54 + 306 = 360 requests; 106,832 + 823,201 = 930,033 tokens;
  108 exact episode usage objects and all recorded attempts retained.
- Raw responses: 360 complete, distinct new IDs, none reused from VNext-03.
- Denominators: six family/schedule cells, nine pairs each; all 18 task scores
  represented. No p-values or independent-confirmation language.
- Frozen inputs: all pinned sources, packages, proposals and binary hashes
  checked; no old-study or core files edited.

Executable audit: `analysis/verify_execution.py`. Machine receipts:
`results/VALIDATION.json` and `results/REPLAY-VALIDATION.json`.

## Issues and required caveats

1. Previously used development tasks generated this hypothesis; perfect arm
   separation does not create fresh external validity.
2. Python adapter commit is not a native authoritative-store commit. XOR
   intentions does not measure storage partial writes. Compiler success is
   separate from joint correctness.
3. Input token totals include growing histories and cached input. Rate-card
   cost is inherited and estimated, not an invoice; episode wall sums are not
   elapsed time. This wave excludes initial writer generation costs.
4. The completion rule is intentionally harsh for SINGLE under a re-inspect
   prompt. The useful finding is that this workflow needs continuation, not
   that single-response reasoning is universally inadequate.

## Presentation review and next action

Exact two-arm and six-cell tables are used rather than charts; the reader can
verify every numerator, denominator and cost directly. Summary and body use
the same limited claim. No render-dependent artifact or visualization is
required for this repository execution package.

Prioritize Minimal Iterative Recovery, keep 02B optional and batch patch
deferred. Do not expand implementation or start fresh/confirmatory studies in
this work package. A later independent workload should be defined by real
requirements, not by selecting tasks where a preferred mechanism wins.
