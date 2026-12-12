# t12 MANIFEST — Derived invariant propagation（wave 5）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: derived invariant propagation · 领域：
> shipping quote（全新，旧套件未使用）。

## Semantic shape fingerprint

- 核心义务：**共享派生值（discount）被多个 downstream calculation
  （quote/label/grand）使用；规则变更后所有依赖保持一致**——正确的
  修法只改派生源；base 无 heavy bonus → hidden 在 heavy 场景 FAIL；
- 与 t09 区分：t09 = 三处独立硬编码副本需同步；t12 = 单派生源 + 多依赖
  自动跟随（agent 若在某个 consumer 内联新规则，hidden 一致性检查会抓）；
- 无 schema / persistence / state-machine / 错误语义。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes (grand sum)
result/error: no
persistence: no
multi-location obligation: no (single derived source)
backward compatibility: no
```

## Complexity descriptors

```text
modules: 1
semantic entities touched: Package / discount / quote / label / grand (5)
cross-module: no
schema change: no
control-flow change: yes (derivation rule)
collection semantics: yes
persistence: no
multi-location obligation: no
backward compatibility: no
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t12_visible_test PENDING
hidden/t12_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（heavy 无 +2，三处输出均错）；
- solution → hidden verifier：**PASS**（4 场景全对）；
- visible：base PASS / solution PASS（light + empty）；
- 确定性：`T12_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
