# t11 MANIFEST — Validation / normalization change（wave 5）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: validation / normalization change · 领域：
> order codes（全新，旧套件未使用）。

## Semantic shape fingerprint

- 核心义务：**canonicalization + 严格 negative cases**——接受多种合法书写
  形式并规约到规范形（去分隔符），同时 malformed 仍全部拒绝；
- 无 schema / persistence / state-machine / 跨模块；错误语义 = 显式拒绝；
- 与旧套件不同构：无 collection 聚合、无状态机、无 schema 演化。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: no
result/error: yes (E_T11_INVALID)
persistence: no
multi-location obligation: no
backward compatibility: no
```

## Complexity descriptors

```text
modules: 1
semantic entities touched: normalize / is_valid / suffix_of / valid_suffix (4)
cross-module: no
schema change: no
control-flow change: yes (normalization pipeline)
collection semantics: no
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
visible/t11_visible_test PENDING
hidden/t11_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（variants 全 BAD）；
- solution → hidden verifier：**PASS**（2 场景全对）；
- visible：base PASS / solution PASS（canonical）；
- 确定性：`T11_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
