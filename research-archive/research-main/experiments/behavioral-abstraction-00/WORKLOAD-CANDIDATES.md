# BEHAVIORAL-ABSTRACTION-00 — Workload Candidates (pre-selection pool)

> Frozen pool, one candidate per semantic shape. Created BEFORE selection.
> Entries record NO expected behavioral-pressure prediction. Selection uses
> only the rules in `WORKLOAD-SELECTION.md` (S1-S6).

## C1 — ranking / scheduling

```text
domain            : maintenance work-order priority scheduler
real objective    : assign a deterministic execution order to work orders
                    under a capacity bound, honoring due dates and priorities
input/output      : work orders with attributes -> ordered schedule + assignments
independent use   : standalone scheduling utility used by any operations desk
source/rationale  : generic software domain; not derived from any Alva corpus
expected friction : NOT RECORDED (selection must not use predicted friction)
```

## C2 — transformation / normalization

```text
domain            : invoice line-item normalizer
real objective    : canonicalize heterogeneous line items (units, formats,
                    rounding) into one normalized representation
input/output      : raw line items -> canonical records + rejected items
independent use   : standalone ingestion pipeline for accounting systems
source/rationale  : generic software domain; not derived from any Alva corpus
expected friction : NOT RECORDED
```

## C3 — reconciliation / merge

```text
domain            : inventory snapshot reconciler
real objective    : merge a system snapshot with a physical-count snapshot
                    into reconciled deltas (matched / missing / extra)
input/output      : two snapshots -> delta report
independent use   : standalone audit tool for warehouse systems
source/rationale  : generic software domain; not derived from any Alva corpus
expected friction : NOT RECORDED
```

## C4 — validation / routing

```text
domain            : support-ticket router
real objective    : classify incoming tickets by rule and route them to the
                    correct queue with the correct priority
input/output      : ticket fields -> queue + priority assignment
independent use   : standalone triage front-end for help desks
source/rationale  : generic software domain; not derived from any Alva corpus
expected friction : NOT RECORDED
```

## C5 — aggregation / deduplication

```text
domain            : event-log aggregator with deduplication
real objective    : aggregate log events by key, drop duplicate events, and
                    emit per-key summaries
input/output      : event stream -> per-key summary records
independent use   : standalone log-processing utility
source/rationale  : generic software domain; not derived from any Alva corpus
expected friction : NOT RECORDED
```

## C6 — dependency / planning

```text
domain            : build-task planner
real objective    : topologically order build tasks from a dependency set,
                    detect cycles, and produce an executable plan
input/output      : task graph -> ordered plan or cycle error
independent use   : standalone planner for small build systems
source/rationale  : generic software domain; not derived from any Alva corpus
expected friction : NOT RECORDED
```

## Rejected candidates (filled at Phase A freeze)

```text
<candidate> : <exclusion reason>
```
