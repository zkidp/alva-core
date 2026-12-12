# h01 MANIFEST — Localized API evolution（1/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Localized API evolution · 领域：inventory selector（确定性、单模块）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3）

- M1 是 schema/scheduling（给 Job 加字段 + claim 读取）；本任务**不涉
  persistence / schema migration / temporal**，是单模块 API 参数扩展；
- M2 是 lease/reclaim 状态机；本任务无状态机、无 lease/expiry/recover；
- M3 是 persisted schema migration；本任务无持久化格式；
- 本任务核心义务：**给现有选择 API 增加显式 policy 参数，更新模块内全部
  调用点，保持 policy=priority 行为不变**——obligation topology = 参数扩展 +
  调用点传播 + 新错误分类，与三个 maintenance shape 不同构。

## Anti-clone audit

- 与 RFC-0003 query replay 无关（无 contains/any/all/find 替换）；
- 与 Record Update（RFC-0001）无关（record 无 schema 变化）；
- 与 A1 change-impact 工具无关（任务在 authoring 时未参考任何 RFC-0005
  operation vocabulary；所需改动均为普通函数参数扩展）。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  47EB4E12DAB4A294518F31B2073DC80F1C411AFEE7EAD54BC88EF3B851E3D113
base AIR export          258A82884B22B79880FBE3968A5C38C186E808AA31869C41AB2014B1884C16C2（
                         793BFF028E28D70010C3558BF9F0F438E13D8FE3CB9EE98FAA0B4C6C7E064CB4）
base-src（author-only）  13C5808B096A17A042D18415073C5E514A44EA5F1B1481EF6850F955712C8C78
solution/（oracle）      F522624C9084B55879DE9E2117F40A6A1A50E3087EC13DA309F22C566D181D80
visible/h01_visible_test FBE7555D057F75DEF87600D3E9C9CF9B1BFDEB4B7D8FFC5EC8D4F2BAFD40E7F4
hidden/h01_verifier.py   158661327DC176E9EECCC7DEDC577DAC4640ECC03296BCD3FAFA488B36E68AEA
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级，见 heldout 根）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级，见 heldout 根）
```

## Self-test 门槛（已过）

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（policy 义务未实现）；
- solution → hidden verifier：**PASS**；
- visible tests：base PASS / solution PASS（visible 故意不覆盖 policy 义务）；
- 确定性：所有输入经 `H01_SCENARIO` env 显式传入，无 wall-clock；
- OFF/ON workspace 语义一致：同一 base AIR + 同一 TASK + 同一 visible +
  同一 hidden；唯一差异 = arm 对应的 canonical AEP 工具文档。
