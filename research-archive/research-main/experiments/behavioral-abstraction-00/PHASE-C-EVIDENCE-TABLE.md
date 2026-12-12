# BEHAVIORAL-ABSTRACTION-00 — Phase C Evidence Table

| workload | observation | behavior family | reuse-site count | fixed-library-only | QUALIFIES / DOES_NOT_QUALIFY | evidence locations |
|---|---|---|---|---|---|---|
| W1 | O1 multi-key order of orders | comparator/order (key extraction) | 1 | YES | DOES_NOT_QUALIFY | w1.alva: sort_key, key_index, sorted_orders, schedule_orders |
| W2 | O1 (none qualifying) | n/a | n/a | n/a | DOES_NOT_QUALIFY | w2.alva: normalize_item, normalize_items |
| W3 | O1 route output order | comparator/order (key extraction) | 1 | YES | DOES_NOT_QUALIFY | w3.alva: route_key, key_index, sorted_routes, route_all |
| W3 | O2 queue/priority derivation | routing/selection | 1 | n/a | DOES_NOT_QUALIFY | w3.alva: queue_of, priority_of, validate |
| W4 | O1 group + summary-key order | comparator/order (key extraction) | 1 | YES | DOES_NOT_QUALIFY | w4.alva: key_of, unique_keys, sorted_summaries, summarize |
| W4 | O2 first/last boundary reduction | combination/reduction (min/max) | 2 | YES | DOES_NOT_QUALIFY | w4.alva: first_ts_for, last_ts_for, summary_for |

This table contains no gate evaluation (no GO/HOLD, no 3/4 or family
threshold assessment). Those are Phase D.
