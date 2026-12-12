# Cached-token breakdown (Exp1 / Exp2) and Luna budget estimate

## Why this matters

`input_tokens` in the frozen runs includes cache reads. For cost, uncached
input and cached input are priced very differently (OpenAI Luna: $1/M
uncached vs $0.10/M cached, 10x). Reporting only total input overstates the
marginal cost of the interaction protocol. This note splits the frozen usage
data and estimates the Luna budget for the planned 48-run second-model
experiment.

## Frozen data (DeepSeek-v4-flash)

| metric (median per run) | Exp1 A | Exp1 C | Exp2 A | Exp2 C |
|---|---:|---:|---:|---:|
| input tokens | 0.19 M | 1.68 M | 0.23 M | 1.00 M |
| of which cached | 0.18 M | 1.65 M | 0.22 M | 0.98 M |
| of which uncached | 0.01 M | 0.03 M | 0.01 M | 0.02 M |
| cached share | 96% | 98% | 96% | 98% |
| output tokens | 2.8 K | 19.3 K | 4.2 K | 12.3 K |

Totals: Exp1 119.5 M input (117.8 M cached, 1.7 M uncached), 1.2 M output.
Exp2 112.0 M input (110.9 M cached, 1.1 M uncached), 0.8 M output.

The cached share is 96--98% in both modes and both experiments: the token
cost of mode C is dominated by re-reading the (nearly static) session
context, not by fresh generation. Two implications:

1. For the paper, report uncached and cached input separately; the
   C-vs-A ratio shrinks from ~8.8x (total input) to ~3x (uncached only) in
   Exp1, which a careful reviewer may probe.
2. For the Luna budget, cache hits dominate, so the cost is far below the
   naive `total_input x $1/M` estimate.

## Luna budget estimate for 8x2x3 = 48 runs

Assume Luna pricing $1/M uncached input, $0.10/M cached input, $6/M output
(prices as quoted; long-context surcharge for requests > 272 K input is
estimated separately because it depends on per-request context, not per-run
totals).

Using the Exp2 volume scaled up to 48 runs (~1.5x Exp2's 48 runs... note
Exp2 is already 48 runs, so use Exp2 totals directly as the upper bound of a
single-model experiment of the same shape):

| component | tokens | rate | cost |
|---|---:|---:|---:|
| uncached input | 1.1 M | $1/M | $1.1 |
| cached input | 110.9 M | $0.10/M | $11.1 |
| output | 0.8 M | $6/M | $4.8 |
| **subtotal** | | | **~$17** |

Plus the 8-run qualification (~1/6 of that, ~$3) and the long-context
surcharge for requests whose context exceeds 272 K input tokens (mode-C runs
regularly reach 1 M context, so the surcharge may be comparable to or larger
than the base input cost; the definitive number requires per-request usage,
which the codex session JSONL records).

**Realistic envelope: $25--$60 for the full Luna qualification + 48 runs.**
The 10x cache discount is the dominant factor; without it the same volume
would be ~$115.

## Action items

- [x] Split cached/uncached for Exp1/Exp2 (this file).
- [ ] Add cached/uncached rows to the paper cost tables and a methodology
  sentence.
- [ ] Record per-request usage (incl. cache fields) in the Luna runner so the
  final Luna cost is auditable from the JSONL.
