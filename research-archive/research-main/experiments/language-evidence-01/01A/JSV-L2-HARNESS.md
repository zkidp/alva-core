# JSV-L2 — Harness (frozen)

> Status: COMPLETE · **434 / 434 PASS** · zero agent / zero model token ·
> baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7).

## Denominator (pre-registered before validator)

```text
JSV-L2-MANIFEST.json   434 included tests / 105 groups / 23 files
inclusion rule         schema-position keywords subset of L1 U L2 U {$schema};
                       bare-boolean schemas excluded (JSV-L1 core);
                       property names are not keywords
L2 keywords            properties · additionalProperties · items · prefixItems ·
                       contains · minProperties · maxProperties · uniqueItems
```

## Pipeline

```text
build_jsv_l2_manifest.py   -> JSV-L2-MANIFEST.json (freeze denominator)
jsv_l2_loader.py           -> cases_l2/ (434 cases, 0 structural errors)
build_jsv_l2_alva.py       -> alva-jsv/l2/src/main.alva + fixtures.jsonl
audit_jsv_l2_transport.py  -> T5/T6 round-trip + SHA audit (434/434 PASS)
alva project check/build   -> out/jsvl2  (ALVA_MAX_AST_NODES=2000000)
run binary > JSV-L2-RUN.log
summarize_jsv_l2.py        -> JSV-L2-RESULTS.json + report MD
```

## Reproduce

```text
export ALVA_MAX_AST_NODES=2000000     # harness knob (L2-P5)
bash run_jsv_l2.sh
```

## Artifacts

```text
JSV-L2-MANIFEST.json
jsv_l2_validator_template.alva
jsv_l2_loader.py / build_jsv_l2_alva.py / audit_jsv_l2_transport.py /
summarize_jsv_l2.py / run_jsv_l2.sh
JSV-L2-MAIN.generated.alva
fixtures.jsonl
JSV-L2-RUN.log / JSV-L2-RESULTS.json
LANGUAGE-EVIDENCE-01A-JSV-L2-REPORT.md
JSV-L2-FRICTION-LOG.md
```
