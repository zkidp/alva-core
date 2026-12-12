# Confirmatory Estimands

## Unit and outcome

The task is the independent paired unit. Each admitted task is executed once in
each arm unless a later, pre-calibration power freeze chooses a fixed replicate
count. If replicates are chosen, they are averaged within task before inference
and never treated as independent tasks.

For task `t`, arm `a`, let `Y(t,a)` be the frozen task-level correctness score.
With one run it is binary. With multiple pre-frozen replicates it is their mean.
A run is correct only when final program validity, public behavioral closure,
hidden acceptance, and regression all pass. Ordinary non-completion is zero;
only predeclared infrastructure-invalid handling differs.

## Primary contrasts

Within `C / CONSTRUCTION_LIMITED`:

`D_C = mean_t [Y(t, CONST_SUPPORT) - Y(t, BEHAV_SUPPORT)]`

Within `B / BEHAVIORAL_CLOSURE_LIMITED`:

`D_B = mean_t [Y(t, CONST_SUPPORT) - Y(t, BEHAV_SUPPORT)]`

The primary estimand is:

`INTERACTION = D_C - D_B`

Positive values mean the relative effect moves toward construction support in
`C` and toward behavioral support in `B`, as T4 predicts.

The confirmatory hypothesis is one-sided:

- `H0: INTERACTION <= delta_I`
- `H1: INTERACTION > delta_I`

`delta_I` is a positive, prospectively justified meaningful-effect boundary.
CONF-00 does not finalize it. It must be chosen for scientific utility before
power results determine sample size and frozen before formal held-out generation.

## Secondary task-level estimands

- Construction stratum aligned utility:
  `A_C = mean[Y(CONST_SUPPORT) - Y(CTRL) | C]`.
- Behavioral stratum aligned utility:
  `A_B = mean[Y(BEHAV_SUPPORT) - Y(CTRL) | B]`.
- Provider cost per task and paired arm cost differences under the frozen
  provider accounting definition.
- Repair headroom at first eligibility.
- Support generated, faithfully delivered, and agent-reachable/consumed rates.
- Public construction closure and public behavioral closure rates.

Delivery is verified from host bytes. Reachability/consumption uses observable
events such as the payload entering a provider request and a subsequent tool or
source action; it never uses chain-of-thought interpretation.

Secondary endpoints are descriptive or multiplicity-controlled only if a later
analysis freeze explicitly says so. They cannot rescue a failed primary.

## Interpretation constraint

If the primary interaction passes but aligned support does not beat `CTRL`, the
study may report relative alignment but not an end-to-end utility gain. If only
one stratum moves, report that heterogeneity without describing a general
alignment law.
