# Optional access was offered, but no snapshot was read

This is an additive interpretation note for the sealed [execution report](REPORT.md),
not a change to inputs, metrics, outcomes, or the operative resolver.

## What the comparison actually establishes

M achieved 48/96 joint-correct episodes; M+Csnap achieved 50/96. The 48 task-paired
mean difference is +2.083 percentage points, with five positive, three negative,
and 40 tied task pairs. Recovery-only scores are 40.0% versus 42.5%; F6 controls
are 100% in both arms. These are descriptive results, not a confirmatory claim.

The optional tool was present in all 96 actual M+Csnap first requests and absent
from all 96 M first requests. Independent raw-response/tool-record inspection
found **zero calls**, not merely zero successful reads. Thus adoption is 0/80
eligible recovery episodes, with zero attempts in the 16 M+Csnap controls too.
No snapshot body was delivered through the optional tool.

Consequently, this wave estimates the delivered optional-access/discovery
comparison. It does **not** establish the value or lack of value of consuming
historical snapshot information. The small observed score difference cannot be
attributed to retrieved snapshot contents. No forced-use rerun, per-protocol
reader analysis, or outcome-based task selection is added.

Source: [accounting](ACCOUNTING.json), [episode summary](EPISODE-SUMMARY.json),
[complete task pairs](TASK-PAIRED-TABLE.json), and the private requests/response
bytes bound by [the evidence manifest](EVIDENCE-MANIFEST.json).

## The family pattern is mixed and budget-limited

F1 favors M+Csnap by 18.75 points; F2 favors M by 12.5 points; F3 favors M by
6.25 points; F4 favors M+Csnap by 12.5 points. F5 is 0% in both arms, with all
32 episodes ending on budget. F6 is 100% in both arms. Floors and ceilings are
not equivalence evidence, and the data do not demonstrate that a default
snapshot-information mechanism improved coordination.

There were 98 commits, all independently joint-correct; 93 budget terminations;
and one max-output incomplete response. The 75 one-sided-intention states
(38 M, 37 M+Csnap) are XOR outcomes, **not** 75 bad commits or measured storage
partial writes. No new storage atomicity claim is made.

## Budget fidelity needs a precise statement

Actual requests followed the frozen prior-usage eligibility rule and exact
`min(8192, remaining output, remaining total)` output-cap formula. That rule
does not reserve input tokens for the next request. As a result, 94 episodes
(48 M, 46 M+Csnap) exceeded 120,000 actual cumulative tokens in the last request:
750,817 excess tokens in total, maximum episode usage 136,766.

No model-requested tool action was dispatched after reported cumulative usage
reached the token threshold. This distinction was checked against every request
and tool record. It does not justify calling 120k an all-in billing hard cap.
The limitation is inherited from the frozen execution rule, disclosed rather
than repaired during the wave. No counts, costs, or outcomes were truncated or
excluded, and no additional execution was performed.

## Two ledgers, no erased incident

Operative: 1,867 provider attempts, 1,773 metered tool calls, 18,834,939 total
tokens; all operative usage known. List-price estimates are $0.55378167 for M
and $0.56659524 for M+Csnap, including reported cache writes, not provider
invoices. See [pricing and category accounting](ACCOUNTING.json).

Actual 04B attempt count: 1,940 = 73 retained historical attempts + 1,867
operative attempts. Historical usage and project billing remain partially
unknown. The historical unknown attempt was not assigned zero tokens or cost.

Core and default recovery behavior remain unchanged. 02B remains optional;
batch patch remains deferred; no confirmatory study or further model execution
is started by this handoff. Return this complete developmental evidence for
interpretation, without asserting snapshot-information efficacy or equivalence.
