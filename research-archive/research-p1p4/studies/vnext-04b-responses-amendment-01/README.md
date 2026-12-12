# 04B Responses Transport Amendment 01

Additive repair from `5f15f662ce05d24eba78add497125f27e2f3eef3`. Original
04B inputs, population, core, recovery helper, snapshots, evaluation and budgets
remain immutable. This changes only the provider wire contract.

The explicit resolver binds Incident 01 to this amendment: all 73 historical
attempts remain retained/non-operative, including the unknown attempt. Its
processing and billing remain unknown, never zero. Execute all 192 corrected
slots in original order, from ordinal 1, concurrency 1. No ordinary retries,
replacement, budget reset or outcome-based exclusion. Any HTTP 400 stops the
wave immediately; other provider failures terminate that episode. A native or
Python host exception stops the wave for incident diagnosis.

The adapter preserves every original message role/content and tool name,
description and parameter schema. Flatten function wrappers; explicitly retain
non-strict semantics (`strict:false` unless already explicit). Map high effort
and output caps; no pro mode or new sampling parameters. Use store/background/
stream false, truncation disabled, no previous_response_id. Every response output
item, including opaque reasoning items, is carried unchanged with tool outputs
in full local history. No provider-side history dependence. Incomplete responses
terminate without executing potentially partial tool calls. Unknown usage stops
the episode with null totals and separately labelled known subtotals.

M has no snapshot tool. M+Csnap has optional read-only access, not live inspection;
F6 has no snapshot and no artificial stale. No hidden evaluator enters the
adapter or model request; the unchanged host evaluator runs after termination.
No begin_recovery, obligation re-registration, core change, or batch patch.

Before corrected request 1: run zero-model tests, freeze all 192 wire bodies
privately, publish only bindings/resolver/validation, commit and push. Execution
preflight enforces clean research/core, origin equality, frozen file hashes,
binary/helper hashes and exact logical/wire re-derivation.

Scientific accounting includes only corrected operative slots. Actual project
attempts include 73 historical plus all corrected attempts; project usage and
cost remain partially unknown. Report all 48 paired task scores, each arm mean
over two directions, D=M+Csnap-M; overall, F1-F6, recovery-only F1-F5, F6 controls.
No p-values, significance gates or SESOI. Raw evidence stays private. Snapshot
adoption is secondary, not a basis for selecting tasks or estimating treatment.

Transport references checked 2026-09-08:

- [Function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Reasoning / stateless history](https://developers.openai.com/api/docs/guides/reasoning)
- [Responses creation](https://developers.openai.com/api/reference/cli/resources/responses/methods/create)

Commands (paths to private data supplied explicitly):

```
python -B test_adapter.py
python -B freeze_amendment.py --core CORE --private ORIGINAL_PRIVATE --wire NEW_PRIVATE_WIRE
python -B freeze_amendment.py --verify --core CORE --private ORIGINAL_PRIVATE --wire NEW_PRIVATE_WIRE
python -B run_responses.py --core CORE --private ORIGINAL_PRIVATE --wire NEW_PRIVATE_WIRE --output NEW_PRIVATE_EVIDENCE --key-file USER_DESIGNATED_KEY
```
