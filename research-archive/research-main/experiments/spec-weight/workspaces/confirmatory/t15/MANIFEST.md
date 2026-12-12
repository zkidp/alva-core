# t15 MANIFEST — Error taxonomy evolution（wave 5）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: error taxonomy evolution · 领域：insurance
> claims（全新，旧套件未使用）。

## Semantic shape fingerprint

- 核心义务：**单一 error 拆成多个具有不同行为/输出的 error classes，且
  Result propagation 保持正确**（每个 class 原样穿过 caller）；
- 与 t02 区分：t02 = collection 内错误聚合（全量拒绝 + 计数）；t15 =
  单点分类 taxonomy（无聚合、无 recovery）；
- 与 h09/h10 区分：h09 = 纵向 provenance；h10 = 横向 selective recovery；
  t15 = 分类细化 + 传播保持；
- 无 schema / persistence / state-machine。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes (claim list)
result/error: yes
persistence: no
multi-location obligation: no
backward compatibility: no
```

## Complexity descriptors

```text
modules: 1
semantic entities touched: Claim / check / process (3)
cross-module: no
schema change: no
control-flow change: yes (error classes)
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
visible/t15_visible_test PENDING
hidden/t15_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（4 类全折叠为 E_T15_REJECT）；
- solution → hidden verifier：**PASS**（2 场景全对）；
- visible：base PASS / solution PASS（valid）；
- 确定性：`T15_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
