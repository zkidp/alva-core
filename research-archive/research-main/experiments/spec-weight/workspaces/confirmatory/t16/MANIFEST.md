# t16 MANIFEST — Multi-step transactional / business rule change（wave 5）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: multi-step transactional / business rule
> change · 领域：till transfer（全新，旧套件未使用）。

## Semantic shape fingerprint

- 核心义务：**多前置条件（amount / 存在性 / 余额 / 新 floor）+ 更新多个
  observable fields（from/to 余额）+ 失败时无部分行为**；
- 只测最终业务语义（BEFORE/AFTER/STATUS），不依赖 A1 或 transaction
  specific tool；
- 与旧套件不同构：非聚合、非状态机、非 schema、非 persistence；
- 错误语义：E_T16_BAD_AMOUNT / NO_ACCOUNT / INSUFFICIENT / FLOOR。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes (account list)
result/error: yes
persistence: no
multi-location obligation: no (single operation, multi-field)
backward compatibility: no
```

## Complexity descriptors

```text
modules: 1
semantic entities touched: Account / transfer / apply_transfer / find_bal (4)
cross-module: no
schema change: no
control-flow change: yes (precondition chain + floor)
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
visible/t16_visible_test PENDING
hidden/t16_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（floor 场景仍转移，余额低于 100）；
- solution → hidden verifier：**PASS**（5 场景全对）；
- visible：base PASS / solution PASS（success + insufficient）；
- 确定性：`T16_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
