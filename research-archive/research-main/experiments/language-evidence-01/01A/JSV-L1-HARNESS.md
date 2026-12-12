# JSV-L1 — Harness (frozen)

> Status: steps 01–12 DONE · transport A APPROVED (T1–T7) ·
> final run **250 / 250 PASS** · zero agent / zero model token.

## Steps completed

```text
01  pin suite @ 6648e819 (draft2020-12)          DONE
02  pin alva-core baseline f54155f               DONE
03-04  JSV-L1 manifest (250 tests/59 groups/15 files)  DONE (frozen)
05-06  deterministic loader (250 cases, 0 structural errors)  DONE
07  Alva Json representation probe               DONE
08  L1 validator in Alva (current language only) DONE
09  run frozen manifest (250 cases)              DONE (250/250 PASS)
10  classify every case                          DONE (250 PASS, 0 other)
11  quantify language pressure                   DONE (see report)
12  freeze report                                DONE
```

## Transport decision (APPROVED: A)

```text
official frozen JSON test
  -> schema-agnostic deterministic loader (serialization only)
  -> lossless generic Json fixture (mechanical Alva data expressions)
  -> baseline Alva Json representation (tag + parallel fields)
  -> ALL JSON Schema validation semantics implemented in Alva
```

Contract T1–T7 (frozen):

```text
T1 lossless 6 JSON types            T2 no schema-keyword knowledge
T3 no pre-validation                T4 no structural normalization
T5 deterministic + per-fixture SHA256
T6 round-trip audit (250/250 PASS)  T7 transport code outside denominator;
                                     Alva-side helpers/discriminators counted
```

Numbers transport as `(n=f64, s=exact canonical lexeme)`; loader-side number
interpretation is JSON semantics (allowed), Alva-side numeric handling is
recorded pressure. JSON grammar parsing stays a LIBRARY_GAP (L1-P2).

## Toolchain

```text
compiler: /home/ubuntu/replay/bins/alva-v0.14.1-rfc0008  (== alva-core f54155f)
run:      alva project check alva.toml
          alva project build alva.toml --out-dir out   (needs ~/.cargo/bin on PATH)
          out/jsvl1/target/debug/jsvl1 > JSV-L1-RUN.log
cases:    /home/ubuntu/replay/language-evidence-01a/cases/*.json + registry.jsonl
```

## Reproduce

```text
python3 build_jsv_l1_alva.py      # composes src/main.alva + fixtures.jsonl
python3 audit_jsv_l1_transport.py # T5/T6 round-trip + SHA audit
alva project check/build          # frozen baseline bin
run binary > JSV-L1-RUN.log
python3 summarize_jsv_l1.py       # results JSON + frozen report MD
```

## Artifacts

```text
LANGUAGE-EVIDENCE-01A-FREEZE.json
JSV-L1-MANIFEST.json
jsv_l1_validator_template.alva
build_jsv_l1_alva.py / audit_jsv_l1_transport.py / summarize_jsv_l1.py
JSV-L1-MAIN.generated.alva
fixtures.jsonl
JSV-L1-RUN.log / JSV-L1-RESULTS.json
LANGUAGE-EVIDENCE-01A-JSV-L1-REPORT.md
JSV-L1-FRICTION-LOG.md
```
