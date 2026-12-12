# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Phase A Selection (Revised)

> Outcome-blind domain-quota selection after corrected scanner
> re-execution. Exactly 2 eligible workloads per frozen domain, in fixed
> within-domain source order.

## Selected 18 workloads (2/domain, 18 distinct repositories)

| domain | workload | candidate | source |
|---|---|---|---|
| serialization/parsing | W1 | C01 | `tidwall/pretty#22` |
| serialization/parsing | W2 | C02 | `mailru/easyjson#296` |
| validation | W3 | C04 | `xeipuuv/gojsonschema#292` |
| validation | W4 | C05 | `santhosh-tekuri/jsonschema#261` |
| security/privacy | W5 | C07 | `caddyserver/certmagic#365` |
| security/privacy | W6 | C08 | `golang/oauth2#805` |
| date-time | W7 | C09 | `araddon/dateparse#166` |
| date-time | W8 | C10 | `adhocore/gronx#67` |
| data-structure/algorithm | W9 | C11 | `workiva/go-datastructures#235` |
| data-structure/algorithm | W10 | C12 | `smallnest/queue#3` |
| build/tooling | W11 | C13 | `goreleaser/goreleaser#6754` |
| build/tooling | W12 | C14 | `google/wire#242` |
| configuration | W13 | C16 | `alexflint/go-arg#297` |
| configuration | W14 | C17 | `kelseyhightower/envconfig#223` |
| API/error semantics | W15 | C19 | `valyala/fasthttp#2198` |
| API/error semantics | W16 | C20 | `go-kit/kit#1296` |
| other | W17 | C22 | `uber-go/zap#1468` |
| other | W18 | C23 | `golang/groupcache#61` |

```text
18 workloads ; 18 distinct repositories ; 9 domains ; exactly 2/domain
```

## Change vs original run (outcome-bearing)

```text
validation domain second workload:
  original: ajv-validator/ajv#2649
  revised : santhosh-tekuri/jsonschema#261
```

## Non-selected eligible (negative provenance)

```text
C03 json-iterator/go#720     (serialization/parsing — 3rd source)
C06 ajv-validator/ajv#2649   (validation — 3rd source)
C15 mgechev/revive#1736      (build/tooling — 3rd source)
C18 ilyakaznacheev/cleanenv#75 (configuration — 3rd source)
C21 labstack/echo#2619       (API/error semantics — 3rd source)
C24 etcd-io/bbolt#1257       (other — 3rd source)
```

## Boundary-blindness

```text
no funnel class / boundary-class inspection during selection
```
