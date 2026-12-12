# JSV-L4a — Harness (frozen)

> Status: COMPLETE · **716 / 717 PASS** · zero agent / zero model token ·
> baseline `f54155f` (bin `alva-v0.14.1-rfc0008`) · transport A (T1–T7)
> + L4 resource registry (Appendix A).

## Denominator (pre-registered before validator)

```text
JSV-L4A-MANIFEST.json   717 included tests / 219 groups
JSV-L4A-REGISTRY.json   86 URI -> raw Json entries (remotes + top-level $id)
inclusion rule          root + transitively reachable referenced resources
                        must stay within L1 U L2 U L3 U
                        {$defs,$ref,$id,$anchor} U {$schema} U annotations;
                        unresolvable external refs (e.g. meta-schema) exclude;
                        $dynamicRef groups excluded (L4b)
```

## Pipeline

```text
build_jsv_l4a_registry.py   -> JSV-L4A-REGISTRY.json (remotes, schema-agnostic)
build_jsv_l4a_manifest.py   -> JSV-L4A-MANIFEST.json (transitive closure rule)
jsv_l4a_loader.py           -> cases_l4a/ (717 cases, per-case base URI)
build_jsv_l4a_alva.py       -> alva-jsv/l4a/src/main.alva + embedded registry
audit_jsv_l4a_transport.py  -> T5/T6 (717 cases + 86 registry entries) PASS
alva project check/build    -> out/jsvl4a  (ALVA_MAX_AST_NODES=5000000)
run binary > JSV-L4A-RUN.log
summarize_jsv_l4a.py        -> results + report (L4 metrics)
```

## L4 metrics (pre-registered, Appendix A.3)

```text
reference-resolution burden   13 helpers / 16 call sites / 5 registry lookups
context propagation width     validate 3 params; ctx 4 fields; 7 valid sites;
                              13 enter sites; 7 record-update sites
full-record reconstruction    1 (ctx0 per case)
scope transitions             51 $id changes · 8 anchor registrations ·
                              1 anchor lookup · 3 resource transitions
recursion/cycle               max static ref chain 3; data-bounded; no guard
URI/string workarounds        7 split · 4 join · 2 slice · 5 prefix · 1 decode
ADT normalized                3.884/value (stable); ADT_DOMAIN_COUNT = 1
```

## Reproduce

```text
export ALVA_MAX_AST_NODES=5000000
bash run_jsv_l4a.sh
```

## Artifacts

```text
JSV-L4A-MANIFEST.json / JSV-L4A-REGISTRY.json
jsv_l4a_validator_template.alva
build_jsv_l4a_registry.py / build_jsv_l4a_manifest.py / jsv_l4a_loader.py /
build_jsv_l4a_alva.py / audit_jsv_l4a_transport.py / summarize_jsv_l4a.py /
run_jsv_l4a.sh
JSV-L4A-MAIN.generated.alva / fixtures_l4a.jsonl
JSV-L4A-RUN.log / JSV-L4A-RESULTS.json
LANGUAGE-EVIDENCE-01A-JSV-L4A-REPORT.md / JSV-L4A-FRICTION-LOG.md
```
