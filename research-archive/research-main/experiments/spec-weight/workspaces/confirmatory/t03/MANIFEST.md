# t03 MANIFEST — Cross-module semantic change（wave 2）

> 状态：**AUTHORING_FROZEN（2026-08-18，self-test 全绿后置位）**。
> Shape: cross-module semantic change · 领域：energy meter / budget（全新，
> 旧套件未使用）。

## Semantic shape fingerprint（为什么不是 h03/h04 改名版）

- 核心义务：**跨模块的语义改写**——"什么计入预算"由 producer（meter 新增
  `budgetable`）定义、aggregator（budget）消费、driver（main）渲染，
  三模块必须协同变化，任何一模块不更新都会破坏契约；
- h03 = 跨模块 public-function rename（机械改名 + 调用点更新）；
  h04 = 跨模块 interface split（单函数拆双函数，消费点分流）；
- t03 = 跨模块**语义**变化（数值含义 + 判定规则 + 输出），不是改名/拆接口；
- 无 schema / persistence / state-machine；错误语义 0。

## 特征标注（非 mechanism 标注）

```text
cross-module: yes (3 modules: meter / budget / main)
public API: yes (verdict 契约变化)
collection semantics: yes (sum over devices)
result/error: no
persistence: no
multi-location obligation: yes (3 modules)
```

## Complexity descriptors（wave-4 约定回填；仅文档，不影响冻结 hash）

```text
modules: 3 (meter / budget / main)
semantic entities touched: Device / budgetable / verdict / main (4+)
cross-module: yes
schema change: no
control-flow change: yes (budget semantics)
collection semantics: yes (sum over devices)
persistence: no
multi-location obligation: yes
backward compatibility: no
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  CDDCACE36C5E3FCC892269E032BF313C0B4AF22EE545E4226E4AB572F0BAA64A
base AIR export          128128943B8E82768B11F826CD83FF8A32A04CE9F50DC2CAE4073870BA9C38CE
base-src（author-only）  0FFA511D17BF1F235FA88971B5910A2335F485BAAAEE3C0392A1FD9563BFDD8C
solution/（oracle）      EF3CC74148CCD78E10B484FA63818AC50A48B19AFBC78FAA007E7817E1E3E743
visible/t03_visible_test B2A92F6A66A4DB3C398F5C93EBA99A14DC2E070C39C9A90894B4BD7304402044
hidden/t03_verifier.py   EFBBB27373D63FAB4B099119104AE2C48734DF624493C75CC514FB7A41F62446
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（eco 仍全额计入；无 ECO 行）；
- solution → hidden verifier：**PASS**（4 场景全对）；
- visible：base PASS / solution PASS（ok + empty）；
- 确定性：`T03_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。

## Self-test 证据（2026-08-18，TREATMENT binary v0.14.1 + CONTROL v0.9）

```text
base check/build        : PASS（两 binary，3 modules）
solution check/build    : PASS（两 binary）
visible base            : PASS（ok + empty）
hidden base             : FAIL（default: OVER 220；over: OVER 300）✓ 期望
visible solution        : PASS
hidden solution         : PASS（4 场景 + V5，含 ECO 行）
air export（两 binary） : PASS；导出 AIR 在两 binary 下均可 build
negative mutation       : budget 仍用 consumption → hidden FAIL（eco 未豁免）
irrelevant mutation     : scenario_default d1 watts 120→130 → hidden FAIL
```

## Verifier quality audit（§6.1）

```text
base visible PASS + hidden FAIL        : ✓
reference solution PASS（visible+hidden）: ✓
negative mutation hidden FAIL          : ✓
irrelevant-but-plausible mutation FAIL : ✓
不检查实现细节 / 不依赖 RFC tool usage / 不泄漏 hidden / 确定性 : ✓
```
