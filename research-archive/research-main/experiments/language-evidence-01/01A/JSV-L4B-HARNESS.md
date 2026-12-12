# JSV-L4b — Harness (frozen)

> Status: COMPLETE · **42/42 PASS (core) + 2/2 PASS (optional secondary)** ·
> zero agent / zero model token · baseline `f54155f`
> (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7) + L4 registry.

## Denominator (pre-registered before validator)

```text
JSV-L4B-MANIFEST.json   42 included tests / 20 groups (core dynamicRef.json)
inclusion rule          root + transitive resources (incl. $dynamicRef targets)
                        subset of L1..L4a U {$dynamicRef,$dynamicAnchor} U
                        {$schema} U annotations; semantic-dependency rule
                        (Appendix A.5): custom metaschema cases excluded;
                        strict-tree excluded (unevaluatedProperties -> L5)
L4b SECONDARY           optional/dynamicRef.json (2 tests) — pointer variant
```

## Pipeline

```text
build_jsv_l4b_registry.py   -> JSV-L4B-REGISTRY.json (86 entries)
build_jsv_l4b_manifest.py   -> JSV-L4B-MANIFEST.json
jsv_l4b_loader.py           -> cases_l4b/ (42 cases)
build_jsv_l4b_alva.py       -> alva-jsv/l4b/src/main.alva
audit_jsv_l4b_transport.py  -> T5/T6 (42 cases + 86 registry) PASS
alva project check/build    -> out/jsvl4b
run binary > JSV-L4B-RUN.log
summarize_jsv_l4b.py        -> results + report
run_jsv_l4b_secondary.sh    -> optional stress (2/2 PASS)
```

## L4b metrics (Appendix A.6)

```text
dynamic-scope representation   dyns = vec string (root-first);
                               dan = map string Json; 4 push sites;
                               immutable unwind (no explicit pop)
context-width delta            Ctx 4 -> 6 fields; validate 3 params;
                               record-update 7 -> 13 sites
dynamic resolution paths       13 dynamic-eligible groups; override +
                               same-target + static fallback all pass
scope search burden            1 dyn_scan def / 2 call sites; 2 dan lookups
ADT_DOMAIN_COUNT               1 (no second tagged-union domain)
URI/string incremental         +1 split over L4a (scope logic, not URI)
ADT normalized                 3.969 / value
```

## Reproduce

```text
export ALVA_MAX_AST_NODES=5000000
bash run_jsv_l4b.sh
bash run_jsv_l4b_secondary.sh
```

## Artifacts

```text
JSV-L4B-MANIFEST.json / JSV-L4B-REGISTRY.json
jsv_l4b_validator_template.alva
build_jsv_l4b_registry.py / build_jsv_l4b_manifest.py / jsv_l4b_loader.py /
build_jsv_l4b_alva.py / audit_jsv_l4b_transport.py / summarize_jsv_l4b.py /
run_jsv_l4b.sh / run_jsv_l4b_secondary.sh
JSV-L4B-MAIN.generated.alva / fixtures_l4b.jsonl
JSV-L4B-RUN.log / JSV-L4B-OPT-RUN.log / JSV-L4B-RESULTS.json
LANGUAGE-EVIDENCE-01A-JSV-L4B-REPORT.md / JSV-L4B-FRICTION-LOG.md
```
