# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase A Selection

> Outcome-blind: NO boundary-class inspection was performed during
> selection.

## Pool facts

```text
eligible candidates : 11 (all retained; no upper bound)
NO_CANDIDATE source : miekg/dns (no issue survives the frozen screens)
selected            : exactly 6
```

## Selection application (frozen source order, greedy feasibility)

| workload | candidate | source | domain |
|---|---|---|---|
| W1 | C01 | `mitchellh/mapstructure#249` | configuration |
| W2 | C02 | `google/go-cmp#338` | validation |
| W3 | C03 | `hashicorp/go-multierror#146` | API/error semantics |
| W4 | C04 | `pquerna/otp#115` | security/privacy |
| W5 | C05 | `samber/lo#788` | data-structure/algorithm |
| W6 | C06 | `spf13/afero#246` | build/tooling |

```text
selected distinct domains : 6 (>=3) ; max per domain : 1 (<=2)
selected distinct repos   : 6 (six DISTINCT repositories)
```

## Non-selected eligible (negative provenance)

```text
C07 stretchr/testify#1940          (other)
C08 gorilla/websocket#1016         (API/error semantics)
C09 go-chi/chi#1106                (API/error semantics)
C10 streadway/amqp#383             (API/error semantics)
C11 prometheus/client_golang#1824  (other)
```

Non-selected because the first six eligible candidates already satisfy the
exactly-6 / >=3-domain / max-2-per-domain constraints in frozen source
order.

## Boundary-blindness

```text
no boundary class inspected during selection
no machine-actionability / expected-class / outcome consideration
```
