# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Phase A Selection

> Outcome-blind domain-quota selection: exactly 2 eligible workloads per
> frozen domain, in fixed within-domain source order. NO funnel/boundary-
> class inspection during selection.

## Selected 18 workloads (2/domain, 18 distinct repositories)

| domain | workload | candidate | source |
|---|---|---|---|
| serialization/parsing | W1 | C01 | `tidwall/pretty#22` |
| serialization/parsing | W2 | C02 | `mailru/easyjson#296` |
| validation | W3 | C04 | `xeipuuv/gojsonschema#292` |
| validation | W4 | C05 | `ajv-validator/ajv#2649` |
| security/privacy | W5 | C06 | `caddyserver/certmagic#365` |
| security/privacy | W6 | C07 | `golang/oauth2#805` |
| date-time | W7 | C08 | `araddon/dateparse#166` |
| date-time | W8 | C09 | `adhocore/gronx#67` |
| data-structure/algorithm | W9 | C10 | `workiva/go-datastructures#235` |
| data-structure/algorithm | W10 | C11 | `smallnest/queue#3` |
| build/tooling | W11 | C12 | `goreleaser/goreleaser#6754` |
| build/tooling | W12 | C13 | `google/wire#242` |
| configuration | W13 | C15 | `alexflint/go-arg#297` |
| configuration | W14 | C16 | `kelseyhightower/envconfig#223` |
| API/error semantics | W15 | C18 | `valyala/fasthttp#2198` |
| API/error semantics | W16 | C19 | `go-kit/kit#1296` |
| other | W17 | C21 | `uber-go/zap#1468` |
| other | W18 | C22 | `golang/groupcache#61` |

```text
18 workloads ; 18 distinct repositories ; 9 domains ; exactly 2/domain
```

## Non-selected eligible (negative provenance)

```text
C03 json-iterator/go#720    (serialization/parsing — 3rd source in domain)
C14 mgechev/revive#1736     (build/tooling — 3rd source)
C17 ilyakaznacheev/cleanenv#75 (configuration — 3rd source)
C20 labstack/echo#2619      (API/error semantics — 3rd source)
C23 etcd-io/bbolt#1257      (other — 3rd source)
```

Non-selected because each domain contributes exactly its first two eligible
sources in frozen order.

## Boundary-blindness

```text
no funnel class / boundary-class inspection during selection
```
