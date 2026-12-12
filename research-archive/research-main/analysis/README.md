# CONFIRMATORY-01 — Analysis scripts

Deterministic, zero-model-token analysis tooling used for the
CONFIRMATORY-01 evidence chain.

```text
extract_rfc0006_mechanism.py   completed-only per-session feature extractor
                              (tools / errors / construction / operand /
                              capability / probes / tokens), frozen discipline:
                              only real completed command/protocol events count

mech_extract_confirmatory.py  Layer-1 wrapper: extracts the 64 confirmatory
                              sessions -> MECHANISM-CONFIRMATORY-01.json

mech_agg_confirmatory.py      Layer-2/3: arm aggregates (T/C ratios),
                              hidden-FAIL classification (G1..G10),
                              targeted-task feature rows

trajectory_read_g67.py        G6/G7 separation helper: per-run successful
                              mutation summary + tail read (used for the
                              five post-mutation trajectory readings)

semantic_integration_landmarks.py
                              frozen-host sequence-level extractor (canonical):
                              first/last mutation & commit, inspect/check/build
                              windows, consumer/source reinspection proxies,
                              mutation-after-failed-check / after-first-commit
                              -> SEMANTIC-INTEGRATION-LANDMARKS.json.
                              Fix applied: no-arg AEP tools carry the shell's
                              closing quote as last token (`commit_transaction'`);
                              tool-name capture strips trailing quotes.
```

Notes:

- Paths inside the scripts are host-specific (`/home/ubuntu/replay/...`) and
  point at the frozen raw evidence, which is not public. The published JSON
  artifacts are the outputs of these scripts.
- The token-aggregation erratum (missing usage → `n_observed`/`n_missing`,
  not zero-fill) is already reflected in the published
  `CONFIRMATORY-01-MECHANISM-AGGREGATE.json`; rerun of `mech_agg` on the raw
  evidence reproduces the corrected numbers (`mech_agg_confirmatory.py` now
  returns `None` for missing tokens instead of zero-filling, and records
  `n_observed` / `n_missing` per arm).
