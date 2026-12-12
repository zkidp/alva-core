# C4.1 - Influence of C152 / C153 (migrate_signature)

Official migrate_signature family-level session Delta = +0.0583 (sum of 40 task-level d(t) = +2.3333)
Diagnostic mean Delta excluding C152 and C153 (38 tasks) = +0.0088

| Candidate | S_TEXT | S_HYBRID | changed_defs | call_sites | diff_lines | obligations | coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C152 | 0/3 | 3/3 | 3.0 (p50.0) | 6.0 (p65.0) | 16.0 (p65.0) | 3.0 (p50.0) | 0.333 (p0.0) |
| C153 | 0/3 | 3/3 | 3.0 (p50.0) | 6.0 (p65.0) | 16.0 (p65.0) | 3.0 (p50.0) | 0.333 (p0.0) |

C152 and C153 are the two migrate tasks with S_TEXT=0 and S_HYBRID=3 (the only 0-to-3 swings in the family). Their static values sit at or near the pool maximum for call sites (6) and diff lines (16), but several other migrate tasks share those maximum values, so percentile ranks are only 50-65; they are not unique on any static feature. Removing them collapses the family-level Delta from +0.0583 to +0.0088, so they are statistically influential outcome cases, not structurally unique tasks. No post-hoc 'high radius' definition was created around them; percentiles are reported on the frozen feature set only.
