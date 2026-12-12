# t09 MANIFEST — Multi-location consistency（wave 4）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: multi-location consistency · 领域：transit
> fare（全新，旧套件未使用）。

## Semantic shape fingerprint（为什么不是 t03 复制版）

- 核心义务：**同一规则在多个独立 consumer 中一致**——新增 senior tier
  必须同时进入 issue（validation）、fare（calculation）、report
  （rendering）三处，任何一处漏改都会在 65 岁边界上被 hidden 抓住；
- t03 = producer→aggregator→driver 的跨模块 semantic flow（数据沿模块
  边界流动）；t09 = 单模块内多 consumer 的规则一致性（同一输入、三处
  独立副本）；
- 无 schema / persistence / state-machine；错误语义 = 无效 rider 拒绝。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: no
result/error: yes (rider rejection)
persistence: no
multi-location obligation: yes (3 sites)
backward compatibility: no
```

## Complexity descriptors（wave 4 起记录，仅供异质性分析，不参与 verdict）

```text
modules: 1
semantic entities touched: Rider / issue / fare / report / run_all (5)
cross-module: no
schema change: no
control-flow change: yes (tier rule + senior branch)
collection semantics: no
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
visible/t09_visible_test PENDING
hidden/t09_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（65 岁仍 adult/fare 10/三处不一致）；
- solution → hidden verifier：**PASS**（3 场景全对）；
- visible：base PASS / solution PASS（standard + invalid）；
- 确定性：`T09_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
