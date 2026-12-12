# h12 MANIFEST — Collection/data transformation（2/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Collection/data transformation · 领域：ledger（单模块；
> filter → grouping → aggregation → projection）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H11）

- 核心义务：**分组聚合 + 确定性投影**（filter → group → count+sum →
  lexicographic projection）；
- 与 H11（filter → dedup → ranking）拓扑不同：本任务无排序/去重，是分组
  统计；
- 分组用当前语言既有能力实现（fold + 字符串 sort builtin），不新增
  primitive；
- 无 schema / persistence / state-machine / Result-policy / 跨模块变化；
- 负金额按真实值参与；空输入固定 `EMPTY`。

## Grouped Aggregation Completeness（analysis metadata）

```text
filter / grouping identity / count / sum / lexicographic order /
empty behavior / negative amounts / accumulation
```

## Anti-clone audit

- 非 fold-best benchmark；非 RFC-0003 query replay；
- 无 grounding 陷阱：正常命名、单模块、无 ambiguous names；
- 不改 public API type / schema。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  5C2634FCDFCC52F45D89DABD24B16D328C01CDCD7C78E5B6933B31110480296B
base AIR export          A0C2ABEC55F344F5D449E188CFCF57BC47E764908D20D07BCE93A9951BA49ABB
base-src（author-only）  3E26A851D3376F7BFF0CF313316BCBAADB97264EAD29DF042FFC0AE9BC193A78
solution/（oracle）      92B106F44A60CC90E23ECA32EC7DE103C3FFE4833A82B828EB01131749108BCA
visible/h12_visible_test E7E90184E52CA28425EFE5E4B979D955C5F756B9EDA257EC6CE9619EC1CB2517
hidden/h12_verifier.py   BC1F2A74D5ADDA7BE8B5664586FAFF5AADA6D04B1CD195B2AB896A742B1CEAA7
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（无 count、无 lexicographic 排序）；
- solution → hidden verifier：**PASS**（6 场景 + unknown）；
- visible：base PASS / solution PASS（basic report + empty）；
- 确定性：`H12_SCENARIO` 显式驱动；permutation 场景验证投影确定性；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
