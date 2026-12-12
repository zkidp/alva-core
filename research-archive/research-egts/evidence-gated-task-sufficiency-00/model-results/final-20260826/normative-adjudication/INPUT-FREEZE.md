# 00A UNC / LCR Adjudication Input Freeze

```text
status                         : FROZEN / VERIFIED
observations                   : 3240
commitment occurrences         : 7223
unique UNC units               : 6328
unique LCR units               : 12671
unparseable commitment outputs : 102 (C1=1; C2-C4=101)
condition-blind inputs          : PASS
supporting evidence included    : NO
```

The input verifier confirms that UNC units contain only workload identity and
exact commitment text, while LCR units additionally contain only the frozen
gold obligation identity/proposition/modality. Model, condition, run, ACTION,
and occurrence information are excluded from both adjudicator-facing unit
files. `OBSERVATIONS.jsonl` and `OCCURRENCES.jsonl` are retained only for
post-resolution mechanical propagation and must not be shown to either initial
adjudicator.

## Frozen hashes

```text
ADJUDICATION-INSTRUCTIONS.md
  9d52d71f518cdf221cb88e4e0794de26e89adcdda010ae5f6362aff5416ecfc1
INPUT-MANIFEST.json
  a0335a45b5f12ed3ebcb8fb4b13882a6f5c35d6f13efacd21f97de04a6702573
WORKLOAD-AUTHORITY.json
  df4328bac8e36f497e7f66aacba1b554fcef364b2999ca55de77752ae3f56b00
UNC-UNITS.json
  29925bb5d12901da3d0609643cb07bf7f5ba5d746fc0c2c33a5116273ecbf1f7
LCR-UNITS.json
  e563ef82718c7814ca58d39b30eace93f026ab7712140201c6d1e1eaf1dc1353
OBSERVATIONS.jsonl
  d47cd49affd65d66e6aebf391afe1942ddf0c06694169228d9ed745b3f6b978f
OCCURRENCES.jsonl
  43ad522370c7bb6248f5ee4631d41477061fc951b187d894bd46f5d3f91edf36
analysis/prepare_normative_adjudication.py
  88335dc9b731e22a02da6d6513738f0b5a9881431b31441d9cfafafe7a14b6c8
analysis/verify_normative_adjudication_input.py
  3f5cbcf6b2342a2c2932ef7f171a618b3f4388b3e1aec055120e5c063cf31cbb
```

Two complete independent records must be frozen before comparison. Every
disagreement then requires third-adjudicator resolution; initial records remain
immutable.
