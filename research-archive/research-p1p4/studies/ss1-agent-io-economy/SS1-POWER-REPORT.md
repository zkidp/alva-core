# SS1 Power Report

## Technical summary

Correctness non-inferiority determines SS1's required size once the token
endpoint is correctly framed against a 10% SESOI. Under the design model, 120
tasks with three replicates per arm reaches at least 0.80 simulated power for a
7.5-point non-inferiority margin at a 0.70 verbose-arm correctness baseline.
The design requires 720 formal model
sessions. No model session was used to obtain this result.

Ten percent is the null-boundary minimum worthwhile reduction, so power there
is correctly near alpha rather than near one. At the 20% design alternative and
middle paired token correlation (0.60), token-test power is 0.9996. Joint PASS
power across three assumed correctness/token task-difficulty loadings is
0.8270–0.8378. At a weaker 15% actual reduction, joint power is only
0.6550–0.6652 and is reported as a material sensitivity.

## Design and synthetic evidence

The deterministic grid uses 5,000 synthetic studies per scenario with
seed `2026090501`. Correctness outcomes are task-paired Gaussian-copula
Bernoulli replicates with task correlation 0.55. Token totals are paired
lognormal with log SD 0.45. These are design assumptions informed by prior
failure modes and plausible variability, not reused E4/E5 observations.

A separate selected-design validation uses 50,000 null-boundary studies with
seed `2026090502`. The primary nominal alpha is conservatively set to 0.04.
Observed boundary rejection rates are 0.04110 for correctness and 0.04172 for
the token SESOI, both below the 0.05 admission cap.

Exact grid tables are used instead of a chart because the reviewer decision
depends on discrete task/replicate/margin cells and their numeric admission
thresholds; a smoothed visual would add no evidentiary precision.

### Correctness power at baseline 0.70, margin 0.075, three replicates

| Tasks | Null-boundary rejection | Preservation power |
|---:|---:|---:|
| 48 | 0.0390 | 0.4906 |
| 60 | 0.0430 | 0.5708 |
| 72 | 0.0358 | 0.6326 |
| 96 | 0.0400 | 0.7558 |
| 104 | 0.0484 | 0.7802 |
| **120** | **0.0422** | **0.8416** |

The table is the broad grid. The separate 50,000-study selected-design result,
not the 5,000-study cell, is the size-admission evidence. This remains a
model-based operating-characteristic check, not proof of distribution-free
finite-sample size.

### Token power beyond the 10% SESOI, correlation 0.60, three replicates

| Tasks | SESOI-boundary rejection (10%) | Power at 15% | Power at 20% |
|---:|---:|---:|---:|
| 48 | 0.0392 | 0.4564 | 0.9452 |
| 60 | 0.0384 | 0.5098 | 0.9752 |
| 72 | 0.0416 | 0.5904 | 0.9916 |
| 96 | 0.0396 | 0.7090 | 0.9988 |
| 104 | 0.0388 | 0.7414 | 0.9994 |
| **120** | **0.0386** | **0.7986** | **0.9996** |

### Margin sensitivity at 120 tasks × three replicates

At the 0.70 baseline and true preservation:

- margin 0.05: power 0.5122;
- margin 0.075: power 0.8416;
- margin 0.10: power 0.9674.

The 0.10 margin is rejected as too permissive for an economy-only treatment.
The 0.05 margin remains a reported sensitivity but would need substantially
more tasks or a different scientific program. The selected 0.075 margin is not
modifiable after task authoring begins.

## Replicates versus fresh tasks

For the selected margin, moving from one to three replicates materially raises
power, but fresh tasks are still required to support the population claim and
eight-stratum balance. At 120 tasks, estimated preservation power increases
materially through three replicates. Replicate four
was not evaluated because it spends sessions on repeated stochastic draws
rather than population breadth; any proposal to add it requires a new design
revision and simulation.

## Limitations and robustness boundary

- The correctness copula correlation, token variance, and cross-endpoint
  loading are assumptions, not fresh pilot estimates.
- The paired t procedure targets the mean task-level difference and log ratio;
  bounded/discrete correctness can deviate from ideal t behavior.
- The conservative 0.04 nominal alpha was calibrated prospectively against the
  design model; fresh blinded pilot variance must still be compared with the
  design envelope before formal admission.
- Floor/ceiling, family heterogeneity, provider token semantics, and actual
  task costs remain unknown until task authoring and calibration.
- No result in this report is confirmatory evidence about ALVA or a model.

## Recommendation

Proceed to treatment-blind task authoring and calibration with a **120-task,
three-replicate, two-arm target**, while keeping formal model execution
unauthorized. Reopen the design if blinded pilot variability lies outside the
simulation envelope or if 120 admitted tasks cannot be constructed without
floor/ceiling distortion.
