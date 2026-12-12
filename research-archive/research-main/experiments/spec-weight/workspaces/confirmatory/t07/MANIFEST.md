# t07 MANIFEST — Persistence compatibility（wave 4）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: persistence compatibility · 领域：equipment
> maintenance records（全新，旧套件未使用）。

## Semantic shape fingerprint（为什么不是 h07/h08 改名版）

- 核心义务：**行式 store 字段级 schema 演化**——3 字段 → 4 字段，
  legacy 行以默认值加载、新格式 round-trip、派生 due 语义、malformed
  拒绝，旧数据不得被错误 reinterpret；
- h07 = enum 变体（P/C → +S）+ encode/decode/render（无 record 字段）；
  h08 = key/value snapshot + checksum 协议（业务状态不变）；
- t07 = record 字段演化 + 派生语义 + backward compat，obligation topology
  不同；
- 错误语义：E_T07_BAD_LINE 显式拒绝。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes (line parsing fold)
result/error: yes (malformed rejection)
persistence: yes
multi-location obligation: no
backward compatibility: yes
```

## Complexity descriptors（wave 4 起记录，仅供异质性分析，不参与 verdict）

```text
modules: 1
semantic entities touched: Record / load / save / due / driver (5)
cross-module: no
schema change: yes (record + line format)
control-flow change: no
collection semantics: yes
persistence: yes
multi-location obligation: no
backward compatibility: yes
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t07_visible_test PENDING
hidden/t07_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（new 格式 BAD_LINE；无 last_service 语义）；
- solution → hidden verifier：**PASS**（7 组场景全对）；
- visible：base PASS / solution PASS（legacy report/roundtrip + empty）；
- 确定性：`T07_SCENARIO` + `T07_STORE` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
