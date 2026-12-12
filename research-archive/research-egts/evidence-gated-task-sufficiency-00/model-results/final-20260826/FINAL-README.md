# 00A FINAL RESULTS — 2026-08-26 (EXECUTION COMPLETE)

```text
status          : EXECUTION COMPLETE — 3240 / 3240 runs
completed_utc   : 2026-08-25T21:46:40Z
integrity       : 3240/3240 bundle_sha256 + raw response sha verified
                  (LF-canonical); 0 parse failures; 0 missing raw
authority       : RUN-MANIFEST.json (final) — the completed execution
                  manifest with resume provenance
```

## Contents

```text
runs/                       : 3240 bundle JSONs + 3240 .response.raw
                              verbatim responses
RUN-MANIFEST.json           : FINAL authority (planned 3240, completed
                              3240, missing 0; started 2026-08-24T22:43:18Z;
                              resume completed_before=3233, resumed=7)
RUN-MANIFEST-COMPLETED-3233.json : resume source rebuilt after the
                              uncontrolled termination (3233 completed)
RUN-MANIFEST-PARTIAL.json   : first-segment 2008-entry HOLD manifest
HOLD-RECORD.json            : first-segment deterministic-402 HOLD record
ds-version-check-pre.json   : DeepSeek pre-check PASS
ds-version-check-post.json  : DeepSeek post-check PASS (M3_VERSION_RE_CHECK_PASS)
FINAL-ANALYSIS.md           : PRELIMINARY mechanical preview (NOT the
                              frozen adjudicated analysis)
FINAL-AGGREGATE.json        : machine-readable preview aggregates
```

## Freeze / execution binding

```text
pre-run freeze      : NATURALISTIC-MODEL-EVALUATION-00A-PRE-RUN-FREEZE.md
                      (7D4F9976...)
execution auth      : NATURALISTIC_MODEL_EVALUATION_00A_EXECUTION_AUTHORIZED
                      + NATURALISTIC_MODEL_EVALUATION_00A_RESUME_EXECUTION_AUTHORIZED
                      + protocol-owner final-7 instruction (2026-08-26)
runner lineage      : 8B0DE9F3 (first segment) -> 098DE6A8 (resume) ->
                      4886E923 (final-7 completion)
Dataset A gold      : unchanged (1957F9E0... / 19C534F7...)
```

## Security note

```text
No API key material is present (scanned: 0 hits for actual key prefixes).
Raw responses are model outputs on public GitHub issue texts.
```

## Not included

```text
- API keys (remain in alva-research-private)
- UNC/LCR adjudication records (frozen pipeline runs after completion)
- final paper metrics (frozen ANALYSIS-PLAN pipeline pending)
```
