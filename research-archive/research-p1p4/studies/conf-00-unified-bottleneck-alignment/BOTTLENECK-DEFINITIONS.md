# Prospective Bottleneck Definitions

## Observable event vocabulary

Classification uses host records only. No chain-of-thought, hidden reasoning,
human interpretation of intent, or formal outcome is an input.

For each calibration run the host records, in order:

- admitted provider request and cumulative budget;
- source revision before and after each accepted text mutation;
- `PUBLIC_CHECK_PASS` or `PUBLIC_CHECK_FAIL` and diagnostic availability;
- `PUBLIC_BEHAVIORAL_VERIFIER_PASS` or
  `PUBLIC_BEHAVIORAL_VERIFIER_FAIL`;
- first eligibility ordinal for each support type;
- terminal reason; and
- post-terminal hidden acceptance and regression outcome used only for scoring.

`PROGRAM_VALIDITY` is public parse/check/compile success.
`PUBLIC_BEHAVIORAL_CLOSURE` is success on the public executable verifier.
`END_TO_END_CORRECTNESS` requires program validity, public behavioral closure,
hidden acceptance, and the frozen regression suite.

## Run-level states

For an unsuccessful strong-baseline run:

- `CONSTRUCTION_OPEN`: no source revision ever reaches
  `PUBLIC_CHECK_PASS` before termination.
- `BEHAVIORAL_OPEN`: at least one source revision reaches
  `PUBLIC_CHECK_PASS`, but no revision reaches
  `PUBLIC_BEHAVIORAL_VERIFIER_PASS` before termination.
- `OTHER_OPEN`: public check and behavioral verifier both pass, but hidden
  acceptance or regression fails, or infrastructure prevents a scientific
  classification.

These states are mutually exclusive. `OTHER_OPEN` is not silently assigned to
either confirmatory stratum.

## Template-level metrics

All rates use the complete prescheduled strong-baseline calibration runs for a
template:

- `strong_baseline_success`: end-to-end-correct runs divided by evaluable runs.
- `construction_closure_frequency`: runs reaching `PUBLIC_CHECK_PASS` divided
  by evaluable runs.
- `behavioral_open_frequency`: `BEHAVIORAL_OPEN` runs divided by evaluable runs.
- `construction_open_frequency`: `CONSTRUCTION_OPEN` runs divided by evaluable
  runs.
- `first_support_eligibility`: fraction and ordinal distribution of runs that
  first become eligible for each support payload.
- `remaining_generation_headroom`: at first eligibility, the minimum of the
  remaining-request fraction and remaining-provider-token fraction under the
  frozen all-in budget. Runs without eligibility have zero headroom for that
  support.

Infrastructure-invalid runs remain visible but are excluded from the scientific
denominator under a rule frozen before calibration. A template exceeding the
frozen infrastructure-failure cap is rejected, not re-run selectively.

## Two prospective strata

`C / CONSTRUCTION_LIMITED` is a calibration-qualified template for which:

1. the strong baseline is neither at the frozen ceiling nor floor;
2. unsuccessful baseline runs are prospectively dominated by
   `CONSTRUCTION_OPEN` rather than `BEHAVIORAL_OPEN`;
3. construction support becomes eligible with the frozen required frequency;
4. its first eligibility retains the frozen minimum headroom; and
5. the competing behavioral-open signature stays below the frozen ambiguity
   bound.

`B / BEHAVIORAL_CLOSURE_LIMITED` is a calibration-qualified template for which:

1. the strong baseline is neither at the frozen ceiling nor floor;
2. unsuccessful baseline runs are prospectively dominated by
   `BEHAVIORAL_OPEN` rather than `CONSTRUCTION_OPEN`;
3. behavioral support becomes eligible with the frozen required frequency;
4. its first eligibility retains the frozen minimum headroom; and
5. the competing construction-open signature stays below the frozen ambiguity
   bound.

Ambiguous, mixed, ceiling, floor, ineligible, late-eligible, or
infrastructure-unstable templates are not admitted. The classification is made
from the calibration pool and frozen by template identity. Formal held-out
tasks inherit that template stratum before execution; their own outcomes never
alter the label.

## Alignment table

| Stratum | `CONST_SUPPORT` | `BEHAV_SUPPORT` |
| --- | --- | --- |
| `C` | aligned | misaligned |
| `B` | misaligned | aligned |

This table cannot be relabeled after calibration or formal execution.
