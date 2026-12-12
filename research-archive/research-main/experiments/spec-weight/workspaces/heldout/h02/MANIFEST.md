# h02 MANIFEST — Localized API evolution（2/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Localized API evolution · 领域：batch slot allocator（确定性、单模块）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ h01）

- 与 h01（参数扩展 + 调用点传播）**拓扑不同**：本任务核心义务是**返回契约
  变更**（bool → 显式 status result）+ 错误分类 + 消费者不吞错误；
- M1 是 schema/scheduling；M2 是 lease/reclaim 状态机；M3 是 persisted
  schema migration —— 本任务无 schema 变化、无状态机、无持久化、无 temporal；
- 数据模型（Slot/Request 字段）在 v1→v2 **不变**，变更完全在函数契约层。

## Anti-clone audit

- 与 RFC-0003 query replay 无关；与 Record Update 无关；
- 与 A1 change-impact 无关；authoring 时未参考任何 RFC-0005 operation
  vocabulary（所需改动为普通返回类型 + 错误码分类）。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  C1DF98319778B2A79677E3960563F7D48DB868073597B301F8CBD2A2FE33F00B
base AIR export          ABCCD053D346CA54EC5BC21A8B693267B45DEEB1E0DB5A6E52B0A41C0C3F8874（
                         FA46F7FD0A1BC5754D98FED33A2437C21486910DFF1C8EF2AD5B177F615874A1）
base-src（author-only）  54472C351D3BBA030CF5FCCDE13F0F11825CFB108284C91095490BABDADC625A
solution/（oracle）      A26B21A647BEA6F1C3C5974291498D6F5CF12E10AF9F667E25A204F5E3AFD0E0
visible/h02_visible_test A53425D3A751A8F9D5CE9750BC800D9A30F67E877A7B3CA7CBE3AFC6073A26D6
hidden/h02_verifier.py   9495324816BC0727812BE0F78E9092C38DD54C854B271FA75C582279394BB2C5
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛（已过）

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（overflow/unknown_slot/zero_amount 未分类）；
- solution → hidden verifier：**PASS**；
- visible tests：base PASS / solution PASS（visible 只覆盖 fit + report，
  不覆盖分类义务）；
- 确定性：输入经 `H02_SCENARIO` env 显式传入，无 wall-clock；
- OFF/ON workspace 语义一致：同一 base AIR + 同一 TASK + 同一 visible +
  同一 hidden；唯一差异 = arm 对应的 canonical AEP 工具文档。
