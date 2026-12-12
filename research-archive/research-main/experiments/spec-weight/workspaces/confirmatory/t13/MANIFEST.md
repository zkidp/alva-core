# t13 MANIFEST — Ordering / tie-breaking semantics（wave 5）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: ordering / tie-breaking semantics · 领域：
> delivery stops（全新，旧套件未使用）。

## Semantic shape fingerprint

- 核心义务：**主排序（due ASC）+ 次级 tie-break（priority DESC）+ 稳定
  性**；hidden 用大量 equal-key 场景钉住；
- 与 h11 区分：h11 = filter + dedup + score DESC/seq ASC；t13 = 无
  filter/dedup，due ASC + priority DESC，键结构与方向不同；
- 与 t06 区分：t06 = fill-ratio 单键 select；t13 = 双键排序 + tie-break；
- 无 schema / persistence / state-machine / 错误语义。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes
result/error: no
persistence: no
multi-location obligation: no
backward compatibility: no
```

## Complexity descriptors

```text
modules: 1
semantic entities touched: Stop / better / order / driver (4)
cross-module: no
schema change: no
control-flow change: yes (comparator)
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
visible/t13_visible_test PENDING
hidden/t13_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（ties 无 priority tie-break）；
- solution → hidden verifier：**PASS**（5 场景全对）；
- visible：base PASS / solution PASS（distinct + single + empty）；
- 确定性：`T13_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
