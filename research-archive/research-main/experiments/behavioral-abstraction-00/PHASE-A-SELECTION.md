# BEHAVIORAL-ABSTRACTION-00 — Phase A Selection

> Applies the frozen selection procedure (WORKLOAD-SELECTION.md S1-S6) to the
> frozen candidate pool (WORKLOAD-CANDIDATES.md). No behavioral-pressure
> prediction is used. No workload implementation is authored.

## Selection table

| candidate | semantic shape | domain | selected | selection-rule reason only |
|---|---|---|---|---|
| C1 | ranking / scheduling | maintenance work-order scheduler | **selected (W1)** | distinct domain; shape coverage; deterministic acceptance; bounded scope |
| C2 | transformation / normalization | invoice line-item normalizer | **selected (W2)** | distinct domain; shape coverage; deterministic acceptance; bounded scope |
| C4 | validation / routing | support-ticket router | **selected (W3)** | distinct domain; shape coverage; S4 preference (validation/routing included) |
| C5 | aggregation / deduplication | event-log aggregator | **selected (W4)** | distinct domain; shape coverage; deterministic acceptance; bounded scope |
| C3 | reconciliation / merge | inventory snapshot reconciler | not selected | two-snapshot merge requires larger acceptance surface (bounded-scope criterion, S3) |
| C6 | dependency / planning | build-task planner | not selected | graph planning + cycle detection exceeds the bounded-scope criterion (S3) relative to the selected set; S4 preference already satisfied by C4 |

## Coverage check

```text
selected shapes: ranking/scheduling, transformation/normalization,
                 validation/routing, aggregation/deduplication
coverage        : 4 of 6 shapes (>= 3 required)              PASS
distinct domains: work-order / invoice / ticket / log        PASS
S4 preference   : validation/routing included (W3)           PASS
Paper-2 reuse   : none (no Resolver/Policy/Event/JSON-Schema) PASS
```

## Explicit statement

No candidate was selected or rejected based on predicted comparator,
predicate, key-extractor, transformation, callable, or other
behavioral-abstraction pressure. Selection reasons above reference only the
frozen rules (domain distinctness, shape coverage, deterministic
acceptance, bounded scope, S4 preference).
