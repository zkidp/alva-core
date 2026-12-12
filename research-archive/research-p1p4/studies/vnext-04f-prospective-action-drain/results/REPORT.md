# VNext-04F prospective OLD-vs-DRAIN

## Result

All 192 frozen prospective episodes terminated. OLD joint correctness was 48/96 and DRAIN was 53/96. Task-level means were 0.500000 and 0.552083; paired DRAIN−OLD was +0.052083 (+5.208 percentage points).

This is developmental mechanism validation, not independent confirmatory evidence. The complete frozen population is retained, and no p-value, SESOI, equivalence claim, or outcome-based filter is introduced.

## Paired results

| Scope | Tasks | OLD | DRAIN | Paired D | Positive / negative / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overall | 48 | 0.500000 | 0.552083 | +0.052083 | 11 / 6 / 31 |
| F1 | 8 | 0.875000 | 0.875000 | +0.000000 | 2 / 2 / 4 |
| F2 | 8 | 0.812500 | 0.937500 | +0.125000 | 3 / 1 / 4 |
| F3 | 8 | 0.125000 | 0.312500 | +0.187500 | 4 / 1 / 3 |
| F4 | 8 | 0.250000 | 0.187500 | -0.062500 | 1 / 2 / 5 |
| F5 | 8 | 0.000000 | 0.000000 | +0.000000 | 0 / 0 / 8 |
| F6 | 8 | 0.937500 | 1.000000 | +0.062500 | 1 / 0 / 7 |
| F1–F5 recovery | 40 | 0.412500 | 0.462500 | +0.050000 | 10 / 6 / 24 |
| F6 controls | 8 | 0.937500 | 1.000000 | +0.062500 | 1 / 0 / 7 |

Each task score first averages its two frozen directions. Full task rows are in `TASK-PAIRED-TABLE.json` and `.md`.

## Delivery and workflow

| Policy | Commits | Budget exhausted | Received | Dispatched | Undispatched | Provider/token-undispatched | Accepted mutation→check | Passed check→commit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OLD | 48/96 | 48 | 970 | 922 | 48 | 48 | 42 | 48 |
| DRAIN | 53/96 | 43 | 957 | 957 | 0 | 0 | 44 | 53 |

DRAIN's implementation check is zero provider/token-caused received-but-undispatched actions. Any nonzero legitimate action gate is retained by reason in `ACCOUNTING.json`; it is not hidden or reclassified.

## Scope and safety

Both policies use the same 04B M model-visible input, tools, model, reasoning, budget formula, and frozen case boundary. The 96 first-request pairs are byte-identical. The only treatment difference is post-response delivery of legal returned actions. The inherited 120k rule remains pre-request cumulative eligibility plus output cap and does not reserve the next input; no overrun semantics were changed.

All committed states passed the unchanged joint verifier and compiler check. Accepted stale writes, invalid integrations, and storage-level partial writes are not inferred from intention outcomes; the explicit safety audit is in `SAFETY.json`.

Raw requests, response bytes, response IDs, tool arguments, task text, and hidden evaluator details remain only in the private archive. No context compaction, snapshot treatment, batch patch, core change, or confirmatory study was performed.
