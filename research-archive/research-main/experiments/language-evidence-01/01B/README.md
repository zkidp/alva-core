# LANGUAGE-EVIDENCE-01B — breadth replication workloads

> Status: **EVIDENCE_FROZEN（34/34 PASS，2026-08-20）** · compiler
> `alva-v0.14.1-rfc0008` (f54155f) 未改动 · zero LLM agents。
> Authoring freeze: `01B-AUTHORING-FREEZE.json` · Clustering/decision:
> `LANGUAGE-EVIDENCE-01B-FINAL-CLUSTERING.md` / `LANGUAGE-EVIDENCE-01B-DECISION.json`
> · Determinism replay: `01B-DETERMINISM-REPLAY.json`。

目的：01A JSV-L1..L5 的 pressure 是否跨领域独立复现（ADT / collection /
record-update / numeric / string / library）。

```text
RESOLVER/  package/dependency resolver（图、约束、冲突、拓扑、cycle）
POLICY/    rules/policy engine（条件求值、优先级、deny 覆盖、flag 累积）
EVENT/     event/log processing pipeline（filter/map/group/sort、聚合、边界）
```

## Results

| workload | cases | result |
|---|---:|---:|
| RESOLVER | 11 | 11/11 PASS |
| POLICY | 12 | 12/12 PASS |
| EVENT | 11 | 11/11 PASS |

Final candidate decision: record-update GO (re-validated 3/3 workloads);
payload enum NO-GO; generics NO-GO. See
`LANGUAGE-EVIDENCE-01B-FINAL-CLUSTERING.md`.

纪律（protocol Appendix B）：

```text
- spec 与 acceptance 与 Alva 实现无关（输入 -> 预期输出）
- 01B authoring 期间不实现、不运行 workload
- 01A JSV-L3..L5 结果不得反向修改已冻结的 01B spec
- acceptance cases 为确定性 JSON，实现时作为外部基准
```
