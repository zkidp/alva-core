# t06 MANIFEST — Collection transformation（wave 3）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: collection transformation · 领域：training
> session prioritization（全新，旧套件未使用）。

## Semantic shape fingerprint（为什么不是 h11/h12 改名版）

- 核心义务：**filter + transform + stable ordering + multiplicity +
  summary**——选择谓词与排序键从 booked 改为 fill ratio，保留重复项
  （不去重）、同 fill 保持输入顺序、输出 TOTAL/BOOKED 汇总；
- h11 = candidate 去重 + seq tie-break + 稳定性；h12 = ledger grouped
  aggregation / projection；
- t06 = 以派生比例作为 filter + sort key 的集合变换，fixture 含 duplicate
  ids、被过滤项、阈值边界、空/单元素，hidden 全部钉住；
- 无 schema / persistence / state-machine / 错误语义。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes
result/error: no
persistence: no
multi-location obligation: no
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t06_visible_test PENDING
hidden/t06_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（mixed/boundary 按 booked 过滤排序）；
- solution → hidden verifier：**PASS**（5 场景全对）；
- visible：base PASS / solution PASS（simple + empty）；
- 确定性：`T06_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
