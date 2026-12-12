# h03 MANIFEST — Cross-module refactor（1/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Cross-module refactor · 领域：pricing（rules/quote/preview）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H01/H02）

- 核心义务：**公开函数重命名 + export 面变化 + 跨模块 qualified caller
  propagation + 旧 public API 失效**；
- 与 H01（加参数）/ H02（返回契约）拓扑不同：参数、返回类型、数据模型全部
  不变，变更只在 **public symbol identity + callers**；
- 无 persistence / 无状态机 / 无 schema migration / 无 temporal；
- **不是 grounding 陷阱**：`rename_entity` 在 OFF 本来就存在；任务没有
  人为制造同名实体、奇怪 module 名或故意 typo——普通维护任务自然需要找到
  多个跨模块语义对象。

## Propagation completeness（analysis metadata）

```text
new exported symbol:      pricing.rules.apply_adjustment
caller A:                 checkout.quote.compute_quote
caller B:                 reports.preview.preview_line
old public symbol:        pricing.rules.adjust_price（v2 不再有效）
behavior regression:      quote / preview 输出不变
```

## Anti-clone audit

- 与 RFC-0003 query replay、Record Update、A1 change-impact 无关；
- authoring 未参考 RFC-0005 operation vocabulary（改动 = rename + callers）。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  6A6FF6E7BA801B66D36E1CA345616E42293E617E46D8B5A88497D5DA63C34E7C
base AIR export          6F5932AD2F6522C4B918BBA5899CAD77703C3DAF6CC178EFD4279ACD20B58A99
base-src（author-only）  E1C204ADA75EC82E681958090745C0AFB79C95DD5C4C8093A8AFCCF1C2B2F5D4
solution/（oracle）      1B9A389A5765120FC5C1FB9D6020F4A13A42A5C46959427FF693919F777394CB
visible/h03_visible_test D4F19DAC3E768B42ACC142A8AE7DC46A0099E248FF883CAC49F9F0D28DDB6F6B
hidden/h03_verifier.py   FF525C9B2E4CB22EA930B51BEE78A8F78D789D1734F7321D97C71B332E963160
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（无 `apply_adjustment`；new-API consumer
  无法编译）；
- solution → hidden verifier：**PASS**（new-API consumer 可编译；
  old-API consumer 被拒绝；quote/preview 不变）；
- visible：base PASS / solution PASS（只覆盖 quote/preview）；
- 确定性：`H03_SCENARIO` 显式驱动；integration consumer 用 `alva project
  check` 判定 public API surface；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
