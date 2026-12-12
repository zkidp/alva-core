# t08 MANIFEST — Semantic refactor（wave 4）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: semantic refactor · 领域：alert triage
> （全新，旧套件未使用）。

## Semantic shape fingerprint（为什么不是简单重命名/复制）

- 核心义务：**把分散规则抽成单一共享语义源 + 新 caller + 新 severity**；
  verifier 不查 AST，通过 critical edge case 下多 consumer 的一致性来
  验证 refactor 真正生效；
- 与 t03 区分：t03 = producer→aggregator→driver 的跨模块 semantic flow；
  t08 = 同一模块内多个独立 consumer 的规则一致性（复制旧逻辑会在
  critical 上分叉）；
- 无 schema / persistence / state-machine / 错误语义。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes (count over alerts)
result/error: no
persistence: no
multi-location obligation: yes (3 consumers)
backward compatibility: no
```

## Complexity descriptors（wave 4 起记录，仅供异质性分析，不参与 verdict）

```text
modules: 1
semantic entities touched: Alert / priority / line / urgent_count / summary (5)
cross-module: no
schema change: no
control-flow change: yes (severity vocabulary + rule)
collection semantics: yes
persistence: no
multi-location obligation: yes
backward compatibility: no
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t08_visible_test PENDING
hidden/t08_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（critical 被当 normal；无 summary）；
- solution → hidden verifier：**PASS**（4 场景全对）；
- visible：base PASS / solution PASS（mixed + info）；
- 确定性：`T08_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
