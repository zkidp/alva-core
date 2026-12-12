# 04B corrected Responses execution

## Technical summary

All 192 operative episodes terminated. Mean task score: M 0.500000, M+Csnap 0.520833; paired mean difference +0.020833 (+2.083 percentage points). This is fresh independent developmental validation, not confirmatory evidence.

Source: [paired summary](PAIRED-SUMMARY.json) and [all 48 paired tasks](TASK-PAIRED-TABLE.md).

## Scope and measurement

48 frozen tasks, eight each in F1-F6; two directions and two arms per task. Per-arm task score is the mean of the two direction-level binary outcomes; D = M+Csnap minus M. Directions are repeated observations, not independent tasks. All scheduled outcomes, including budget/tool/provider failures, remain included. Joint correctness is the unchanged host-side authoritative-state evaluator, not commit success or model self-report.

Both arms use the unchanged 04A minimal recovery loop. M+Csnap adds only optional historical snapshot access. The 160 recovery continuations and 32 serial controls start from scripted zero-model native proposals. This does not measure initial agent planning, generic merging, full 02B lifecycle, or long-session forgetting.

## Complete paired comparison

| Scope | Tasks | M mean | M+Csnap mean | Paired D | Positive / negative / tied tasks |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overall | 48 | 0.500000 | 0.520833 | +0.020833 | 5 / 3 / 40 |
| F1 | 8 | 0.687500 | 0.875000 | +0.187500 | 3 / 0 / 5 |
| F2 | 8 | 1.000000 | 0.875000 | -0.125000 | 0 / 2 / 6 |
| F3 | 8 | 0.187500 | 0.125000 | -0.062500 | 0 / 1 / 7 |
| F4 | 8 | 0.125000 | 0.250000 | +0.125000 | 2 / 0 / 6 |
| F5 | 8 | 0.000000 | 0.000000 | +0.000000 | 0 / 0 / 8 |
| F6 | 8 | 1.000000 | 1.000000 | +0.000000 | 0 / 0 / 8 |
| F1-F5 recovery only | 40 | 0.400000 | 0.425000 | +0.025000 | 5 / 3 / 32 |
| F6 controls | 8 | 1.000000 | 1.000000 | +0.000000 | 0 / 0 / 8 |

These are descriptive paired results over the complete frozen population. The family rows retain eight tasks each; recovery-only and control rows answer different questions. No p-value, SESOI, equivalence claim or post-hoc task filter is introduced.

## Requests, tokens and estimated cost

| Arm | Joint-correct episodes | Attempts | Tool calls | Total tokens | Estimated USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| M | 48 / 96 | 947 | 899 | 9533002 | 0.553782 |
| M+Csnap | 50 / 96 | 920 | 874 | 9301937 | 0.566595 |

Snapshot adoption: 0 / 80 eligible M+Csnap recovery episodes (0.00%). Controls and failed read attempts are separate in [accounting](ACCOUNTING.json). A read does not identify cognitive use. The no-later-accepted-mutation proxy remains explicitly a proxy in [episode summaries](EPISODE-SUMMARY.json). No adoption-conditioned treatment effect is estimated.

Cost is a list-price estimate, not an invoice: $0.20/M ordinary input, $0.02/M cache-read, $0.25/M cache-write, $1.20/M output, using actual reported cache categories. Missing usage/cache fields produce UNKNOWN, not zero. [OpenAI Luna pricing, checked September 8, 2026](https://developers.openai.com/api/docs/models/gpt-5.6-luna). These totals describe the delivered workflow; they do not isolate snapshot text length from extra turns, tool use or other behavior.

Budget caveat: the frozen rule tests cumulative usage before a request and caps its output at min(8192, remaining output, remaining total). It does not reserve the next input tokens. Therefore the last request can take actual episode usage above 120k; this is not a claim that every billed episode remained below 120k. No usage is truncated, no budget algorithm is changed mid-wave and no affected episode is excluded. 94 episodes exceeded 120k, with 750817 known tokens above that threshold in total. See the per-episode overrun fields.

## Historical and operative accounting stay separate

The operative wave contains 1867 provider attempts. Actual project attempts total 1940, including 73 retained historical incident attempts (72 HTTP 400, one unknown processing/billing). Historical usage and actual project cost remain partially unknown. The explicit Incident-01-to-Amendment-01 resolver supersedes the incompatible wire contract, not unfavorable observed outcomes. It is not latest-wins.

## Validation and interpretation limits

All actual first requests match the frozen wire hashes. Every continuation was reconstructed from full prior response output and actual tool results; receipts, usage, IDs and final authoritative evaluations were checked. Original inputs, historical evidence, core, binary and helper remain unchanged. Private raw evidence is archived with a per-file hash manifest; public exports contain summaries/hashes rather than task text, hidden oracles or credentials.

One-sided intention loss is reported separately. Storage-level partial writes are NOT MEASURED by XOR of obligation outcomes. Compiler, structural and behavioral checks are the existing bounded checks, not a proof for arbitrary programs.

Stop here for developmental interpretation. No default-product rollout, new benchmark, batch patch or large confirmatory study is started. Neither ties nor a ceiling establish equivalence; any product decision must consider the full paired pattern and cost within these scope limits.
