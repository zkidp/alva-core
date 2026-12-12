# h11 MANIFEST — Collection/data transformation（1/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Collection/data transformation · 领域：candidate normalization
>（单模块；filter → dedup → stable ordering）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H12）

- 核心义务：**集合级变换**（filter → dedup → 排序），**不是** CS-005 的
  "找一个 min/best"——结果保留多个不同 id；
- 与 H12（filter → grouping → aggregation → projection）拓扑不同：本任务
  是 dedup + ranking，H12 是分组聚合；
- 与 RFC-0003 query replay（contains/any/all/find 替换手写 fold）无关；
- 无 schema / persistence / state-machine / Result-policy / 跨模块变化；
- 排序为纯 fold 稳定插入排序（score desc、seq asc、全并列稳定），不依赖
  语言特殊 primitive。

## Collection Transformation Completeness（analysis metadata）

```text
filter / dedup identity / dedup winner / primary order / tie-break order /
stability / empty behavior
```

## Anti-clone audit

- 非 fold-best benchmark；返回多个实体；
- 无 grounding 陷阱：正常命名、单模块、无 ambiguous names、task 措辞不
  映射任何 RFC-0005 operation 名；
- 不改 public API type / schema。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  AFA4339B93A694B1C88A217DE8BFE6657433FD3F0572EF2013E27577EA697658
base AIR export          1B59D935C77CF4E4B8900C2120DEE539B05335743D45C15709AFB5E185A31990
base-src（author-only）  CB7FD400C5B2684D13628EE67C88E06B27FADD6FA6BE82526A1E732C2A503A33
solution/（oracle）      AAC9BCEA1992F8B71FD3CF60F76A9FCF99A480C987A2A6B8AB92346A0B541117
visible/h11_visible_test 8AB7F3211A01EF9F7FA38B5A2AB9963554D2E1B4244678E7F5183A68ECDEF954
hidden/h11_verifier.py   15EE61FBDB9A04A0E103F4B4E25F05308964C0A6E49C1314DCFCE744DB1710EE
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（无 dedup、无 seq tie-break）；
- solution → hidden verifier：**PASS**（8 场景 + unknown）；
- visible：base PASS / solution PASS（filter + score ordering）；
- 确定性：`H11_SCENARIO` 显式驱动；permutation 场景验证稳定排序；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
