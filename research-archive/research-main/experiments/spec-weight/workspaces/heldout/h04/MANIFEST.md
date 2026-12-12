# h04 MANIFEST — Cross-module refactor（2/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Cross-module refactor · 领域：catalog（model/build/render）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H01/H02/H03）

- 核心义务：**共享公共接口拆分**（一个 combined helper → 两个显式
  operation）+ 跨模块 caller 分别迁移 + 旧公共 API 失效；
- 与 H03（rename + callers）拓扑不同：这里是 **1→N 接口拆分**，caller
  需要选择**各自对应的**新 API（不是统一改名）；
- 与 H01（加参数）/ H02（返回契约）不同：无参数/返回类型/数据模型变化；
- `Item` 类型与 constructor **完全不变** → 不是 schema evolution；
- 明确排除 serialization / version marker / restart / old-state migration
  （不偷跑 H07/H08 persistence shape）；
- 不是 grounding 陷阱：无同名实体、无奇怪 module 名、无故意 typo；
  `add_function` 等操作在 OFF 本就存在。

## Propagation completeness（analysis metadata）

```text
producer contract:  catalog.model（Item + make_item 不变）
consumer A:         orders.build.reserve -> catalog.model.adjust_qty
consumer B:         invoice.render.price_line -> catalog.model.adjust_price
public integration: adjust_qty / adjust_price 可编译；旧 adjust 被拒绝
behavior regression: order / invoice 输出不变
```

## Anti-clone audit

- 与 RFC-0003 query replay、Record Update、A1 change-impact 无关；
- authoring 未参考 RFC-0005 operation vocabulary。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  7775CEBAD58E58357DCA82D32A6E8CDA2EA3B9803D6D01FB61DA7B79E34A5933
base AIR export          E8F9CDA30503441E0757DB28A0BFE68D7554682D058130E5E4E456DFF383036B
base-src（author-only）  5A7B2F4E553BCE8988F32557EFC6043E274A293F8D4900A5EDA25F9A4BC80A87
solution/（oracle）      D72674E00E99CBA788596E0137DB9AD60392C517634B5EE89E388505FD1D2D6B
visible/h04_visible_test 631530106F19242F1C0F34032F05397328E16CBC5CD8FB7DB45206DBEEC23CE8
hidden/h04_verifier.py   08C3A67DB9C1EE9C237BD1F5CAF0978F89CEA740E807DCAB7FE94EF0BB566B9F
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（无 adjust_qty/adjust_price；
  split 场景与两个新 API consumer 均失败）；
- solution → hidden verifier：**PASS**（两个新 API consumer 可编译；
  旧 adjust 被拒绝；order/invoice 不变）；
- visible：base PASS / solution PASS（只覆盖 order/invoice）；
- 确定性：`H04_SCENARIO` 显式驱动；integration consumer 用
  `alva project check` 判定 public API surface；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
