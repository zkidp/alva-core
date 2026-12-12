# JSV-L3 — Harness (frozen)

> Status: COMPLETE · **582 / 582 PASS** · zero agent / zero model token ·
> baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7).

## Denominator (pre-registered before validator)

```text
JSV-L3-MANIFEST.json   582 included tests / 159 groups / 28 files
inclusion rule         schema-position keywords subset of
                       L1 U L2 U {allOf, anyOf, oneOf, not, if, then, else}
                       U {$schema}; bare-boolean top-level schemas excluded
                       (JSV-L1 core); boolean SUBSCHEMAS inside composition
                       included; property names are not keywords
composition groups     allOf 12 · anyOf 8 · oneOf 11 · not 8 · if-then-else 12
```

## Pipeline

```text
build_jsv_l3_manifest.py   -> JSV-L3-MANIFEST.json (freeze denominator)
jsv_l3_loader.py           -> cases_l3/ (582 cases, 0 structural errors)
build_jsv_l3_alva.py       -> alva-jsv/l3/src/main.alva + fixtures.jsonl
audit_jsv_l3_transport.py  -> T5/T6 round-trip + SHA audit (582/582 PASS)
alva project check/build   -> out/jsvl3  (ALVA_MAX_AST_NODES=2000000)
run binary > JSV-L3-RUN.log
summarize_jsv_l3.py        -> JSV-L3-RESULTS.json + report MD (7 metrics)
```

## Composition metrics (pre-registered)

```text
recursive_validate_calls       1 per keyword (allOf/anyOf/oneOf/not/if/then/else)
valid_unwrap_calls             1 definition · 12 call sites · 8 in predicates
manual_exactly_one             1 count fold (oneOf)
composition_short_circuit      allOf early-false · anyOf early-true ·
                               not single-eval · if evaluated once
intermediate materialization   26 let bindings · 45 helpers · 7 folds ·
                               1 composition helper (count_valid)
control_flow_depth             max if 7 · max fold 3
ADT normalized                 irrelevant/value = 3.855 (L1 3.808 / L2 3.847)
```

## Reproduce

```text
export ALVA_MAX_AST_NODES=2000000
bash run_jsv_l3.sh
```

## Artifacts

```text
JSV-L3-MANIFEST.json
jsv_l3_validator_template.alva
jsv_l3_loader.py / build_jsv_l3_alva.py / audit_jsv_l3_transport.py /
summarize_jsv_l3.py / run_jsv_l3.sh
JSV-L3-MAIN.generated.alva
fixtures_l3.jsonl
JSV-L3-RUN.log / JSV-L3-RESULTS.json
LANGUAGE-EVIDENCE-01A-JSV-L3-REPORT.md
JSV-L3-FRICTION-LOG.md
```
