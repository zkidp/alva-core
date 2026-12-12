# Future P3-03 pilot gate

The future 12-slot developmental pilot remains `NOT_STARTED`. It may be authorized only after an independent review confirms:

- G0 feasibility and stale-rebase validation remain PASS;
- exact S0/S1 model-surface hashes match;
- the six fresh private tasks and all reference/mutant/regression hashes remain unchanged;
- all baseline/reference/mutant qualifications remain PASS;
- each slot uses a fresh session and checkout, with no trajectory transfer;
- a fixed alternating 6-task × 2-arm schedule, model, reasoning, and resource budget are frozen before the first request;
- S1 exposes zero explicit transaction-lifecycle calls.

Candidate outcomes are task correctness, regression correctness, recovery success, accepted stale write, partial publication, invalid integration, lost update, provider tokens, generation/tool calls, repair turns, and visible substrate-specific failures.

`VISIBLE_SUBSTRATE_BURDEN` means model-visible errors or extra ordinary-tool turns attributable to transparent substrate behavior, while explicit transaction-lifecycle calls remain exactly zero.

No model execution is authorized by this document.
