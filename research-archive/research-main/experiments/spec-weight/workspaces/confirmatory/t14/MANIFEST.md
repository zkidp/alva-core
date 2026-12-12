# t14 MANIFEST — Backward-compatible API extension（wave 5）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: backward-compatible API extension · 领域：
> parking fees（全新，旧套件未使用）。

## Semantic shape fingerprint

- 核心义务：**旧 API 行为严格保持 + 新入口提供额外语义**（extended_total
  加 extra hours）；hidden 同时复验旧场景（防止新逻辑污染旧 API）与新
  场景；
- 与 t01 对照：t01 = breaking（必选参数 threading，旧调用全改）；t14 =
  backward-compatible（旧入口不动，纯新增）；
- 与 t10 区分：t10 = 结构重组 + 新 list API 复用共享规则；t14 = 纯 API
  扩展，无重组；
- 无 schema / persistence / state-machine / 错误语义。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: yes (new extended_total)
collection semantics: no
result/error: no
persistence: no
multi-location obligation: no
backward compatibility: yes
```

## Complexity descriptors

```text
modules: 1
semantic entities touched: Entry / total / extended_total (3)
cross-module: no
schema change: no
control-flow change: no
collection semantics: no
persistence: no
multi-location obligation: no
backward compatibility: yes
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t14_visible_test PENDING
hidden/t14_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（extended 场景 unknown）；
- solution → hidden verifier：**PASS**（2 场景全对，旧场景保持）；
- visible：base PASS / solution PASS（old）；
- 确定性：`T14_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
