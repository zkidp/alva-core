# 01B-R3 — Event / log processing pipeline

## Objective

Transform a list of raw events through a deterministic pipeline of stages
(filter / map / group+aggregate / sort). Exercises: ordered iteration,
filtering, field extraction, grouping, numeric aggregation, stable sorting,
empty and edge inputs.

## Input

```json
{
  "events": [
    { "ts": 3, "type": "click", "payload": { "page": "home", "amount": 2 } },
    { "ts": 1, "type": "view", "payload": { "page": "docs" } }
  ],
  "pipeline": [
    { "stage": "filter", "field": "type", "op": "eq", "value": "click" },
    { "stage": "map", "target": "page" },
    { "stage": "group", "key": "page",
      "aggs": [ { "op": "count" }, { "op": "sum", "field": "amount" } ] },
    { "stage": "sort", "by": "count", "dir": "desc" }
  ]
}
```

## Stages

```text
filter  keep events where <field> <op> <value>; ops: eq/ne/gt/gte/lt/lte/in
        (same semantics as POLICY; missing field -> false)
map     replace each event with an object containing just the extracted
        payload field: { "<target>": payload.<target> }
group   group by key field (payload field name); aggs:
          count               number of events in group
          sum <field>         sum of numeric payload values; non-numeric
                              values contribute 0; absent field contributes 0
          min <field>         minimum numeric value (ignores non-numeric)
          max <field>         maximum numeric value (ignores non-numeric)
        group output: { "key": <value>, "<agg>": <result>, ... } in agg
        declaration order
sort    order groups/events by <by> field asc/desc; ties keep previous order
        (stable)
```

Stages run left to right; the output is the result of the last stage.

## Semantics

1. `filter` preserves input order.
2. `map` output preserves input order; extraction is by payload field name.
3. `group` output order = first appearance of each key (input order); agg
   results deterministic.
4. `sort` is stable (ties retain previous order).
5. Empty `events` -> filter/map produce `[]`; group produces `[]`; sort of
   `[]` -> `[]`.
6. Empty `pipeline` -> output equals input events verbatim.
7. Out-of-order timestamps are NOT reordered unless a sort stage says so.
8. Duplicates are preserved (no dedup).

## Output

```json
[ { "key": "home", "count": 1, "sum": 2 }, ... ]
```

## Determinism

Same input -> byte-identical output. Group order and sort tie order are
fixed as above.
