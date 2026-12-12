# t04 MANIFEST — Record/schema evolution（wave 2）

> 状态：**AUTHORING_FROZEN（2026-08-18，self-test 全绿后置位）**。
> Shape: record/schema evolution · 领域：library book catalog（全新，旧套件
> 未使用）。

## Semantic shape fingerprint（为什么不是 M1/h07/h08 改名版）

- 核心义务：**schema 演化 + 派生字段一致性 + 多构造点**——Book 增加
  `category`，由 pages 派生，helper 与内联构造点都必须一致填充，新投影
  catalog 展示；
- M1 = 加 priority 字段 + 单个 claim 读取（无派生规则、无新投影）；
  h07/h08 = persistence 变体 / 快照协议（本任务无 persistence）；
- t04 = 派生字段 + 多构造点 + 消费投影，义务拓扑不同；
- 无 persistence / state-machine / 错误语义。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no (record schema + projection)
collection semantics: yes (catalog over books)
result/error: no
persistence: no
multi-location obligation: yes (2 construction sites + projection)
```

## Complexity descriptors（wave-4 约定回填；仅文档，不影响冻结 hash）

```text
modules: 1
semantic entities touched: Book / category_of / mk_book / catalog / find (5)
cross-module: no
schema change: yes
control-flow change: no
collection semantics: yes (catalog)
persistence: no
multi-location obligation: yes
backward compatibility: no
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  72F2C898FDCD59CC5F1B837B196857132B3EB693E8EE205470B6081EB81BAB2B
base AIR export          495A5A55470BB695999FC1B5C246691CF6EDD767AE3C5EA106B2F4DC0333A2BF
base-src（author-only）  2AF0EB6768B95DD1035791048C53A20E0A8A3DFD13E32E13C88D4BF0F99E856B
solution/（oracle）      6D5C2DCD81AEA2D6ACE68ECA2413433EF94C58D0F48360857779CA211B1896F4
visible/t04_visible_test 660A4FF94A190E7F906BF2BAAC6395F7ECE17B084089A3D3801B9F3C887384AC
hidden/t04_verifier.py   6E9C76E9A499482BC3EF151B06DCA1F16400F3CAC735D9B94EAF82760FDF8776
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（catalog 无 category；95/100 边界缺失）；
- solution → hidden verifier：**PASS**（4 场景全对）；
- visible：base PASS / solution PASS（find + find_missing + empty）；
- 确定性：`T04_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。

## Self-test 证据（2026-08-18，TREATMENT binary v0.14.1 + CONTROL v0.9）

```text
base check/build        : PASS（两 binary）
solution check/build    : PASS（两 binary）
visible base            : PASS（find + find_missing + empty）
hidden base             : FAIL（catalog 无 category）✓ 期望
visible solution        : PASS
hidden solution         : PASS（4 场景 + V5，含 95/100 边界）
air export（两 binary） : PASS；导出 AIR 在两 binary 下均可 build
negative mutation       : threshold 100→90 → hidden FAIL（b4 95p 变 standard）
irrelevant mutation     : b1 pages 120→121 → hidden FAIL
behavior-only 验证       : b3 title 变更（不可观测）→ hidden PASS（不过度检查）
```

## Verifier quality audit（§6.1）

```text
base visible PASS + hidden FAIL        : ✓
reference solution PASS（visible+hidden）: ✓
negative mutation hidden FAIL          : ✓
irrelevant-but-plausible mutation FAIL : ✓
不可观测变更（title）不误伤             : ✓（行为-only）
不检查实现细节 / 不依赖 RFC tool usage / 不泄漏 hidden / 确定性 : ✓
```
