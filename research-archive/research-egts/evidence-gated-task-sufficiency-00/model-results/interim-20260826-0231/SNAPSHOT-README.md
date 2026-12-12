# 00A INTERIM RESULTS SNAPSHOT — 2026-08-26 02:31 AEST

```text
kind          : point-in-time snapshot (execution in progress)
coverage      : 2506 / 3240 runs (first segment 2008 + resumed 498)
authority     : NOT final — final authority is the completed RUN-MANIFEST.json
status        : execution continues after this snapshot
```

## Contents

```text
runs/                   : 2506 bundle JSONs + 2506 .response.raw verbatim
                          responses (SHA-bound inside each bundle)
RUN-MANIFEST-PARTIAL.json : first-segment 2008-entry SHA-bound manifest
                          (HOLD evidence; LF-canonical pin
                           907a957e...)
HOLD-RECORD.json        : first-segment controlled HOLD (deterministic
                          402, W056 deepseek C2 r1)
ds-version-check-pre.json : DeepSeek official-source pre-check PASS
INTERIM-ANALYSIS.md     : PRELIMINARY mechanical preview (NOT the frozen
                          analysis; see caveats inside)
INTERIM-AGGREGATE.json  : machine-readable preview aggregates
```

## Freeze binding (unchanged authority)

```text
execution authorization : NATURALISTIC_MODEL_EVALUATION_00A_RESUME_EXECUTION_AUTHORIZED
HEAD                     : 1af8d69e0f82452ec609b4daf9cc9935abecf5e
current runner           : 098DE6A87280575B592E68ABBE073138743F53F78E1DD41571B430FBFE81C4BD
resume source            : partial 907a957e... / hold ecf4b505... /
                           ds-precheck b80aa5fd... / 2008 / 1232 /
                           W056__deepseek_v4_flash__C2__r1.json
```

## Security note

```text
No API key material is present in this snapshot (scanned: 0 hits for the
actual key prefixes). Raw responses are model outputs on public GitHub
issue texts.
```

## Not included

```text
- API keys / key files (remain in alva-research-private)
- final RUN-MANIFEST.json (written only when the 3240-run execution completes)
- UNC/LCR adjudication records (frozen pipeline runs after completion)
```
