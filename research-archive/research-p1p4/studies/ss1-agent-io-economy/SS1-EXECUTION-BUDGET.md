# SS1 Execution Budget

## Session budget

| Phase | Tasks | Arms | Replicates | Sessions | Confirmatory? |
|---|---:|---:|---:|---:|---|
| telemetry smoke | synthetic only | 2 | bounded | max 12 | no |
| blinded calibration | 16 | 2 | 2 | 64 | no |
| formal execution | 120 | 2 | 3 | 720 | yes |
| incident reserve | n/a | n/a | n/a | max 24 | no new denominator |
| **absolute model-call ceiling** |  |  |  | **820** |  |

The 12 smoke calls are not authorized by this document and may be replaced by
provider sandbox/replay validation if available. They cannot use formal tasks.

## Token envelope

Because the model/provider is not yet frozen, this design does not invent a
dollar estimate. The execution authorization must bind a price manifest and
derive currency cost mechanically. Planning envelopes use total API tokens per
session only:

| Scenario | Tokens/session | Calibration | Formal | Smoke max | Incident max | Total max |
|---|---:|---:|---:|---:|---:|---:|
| low | 40,000 | 2.56M | 28.80M | 0.48M | 0.96M | 32.80M |
| base | 70,000 | 4.48M | 50.40M | 0.84M | 1.68M | 57.40M |
| high | 120,000 | 7.68M | 86.40M | 1.44M | 2.88M | 98.40M |

The formal runner must stop before exceeding the separately authorized token
or currency ceiling. Cached tokens are reported separately but are not assumed
free. Reasoning tokens are included when the provider reports them.

## Time envelope

At a planning median of 12 minutes per session, formal execution represents
about 144 sequential hours. Concurrency may reduce elapsed time but not session
or token count. The final concurrency cap must be load-tested and frozen; arm
balance must be maintained in every execution block.

## Budget decisions

- Do not reduce task count after task outcomes are visible.
- If 720 formal sessions are unaffordable, return to design review; do not
  silently weaken the margin, reduce replicates, or relabel an underpowered run.
- Reserves replace unavailable tasks, not failed outcomes, and do not increase
  the 720-session denominator.
- Incident reruns are capped at 24 calls, require a frozen outcome-blind
  incident record, remain append-only, and cannot overwrite or enlarge the
  confirmatory denominator.
- The runner must fail closed before model call 821 across smoke, pilot, formal,
  and incident namespaces combined.
