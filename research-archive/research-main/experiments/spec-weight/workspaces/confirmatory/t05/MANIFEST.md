# t05 MANIFEST — State-machine change（wave 3）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: state-machine change · 领域：warehouse
> inspection（全新，旧套件未使用）。

## Semantic shape fingerprint（为什么不是 h05/h06 改名版）

- 核心义务：**新增一条合法 transition（rejected → checked 的 recheck）+
   保留既有合法/非法路径 + 事件序列验证**；
- h05 = staged job 收紧 transition graph（删除/收紧边）；h06 = approval
  workflow 的 transition + associated-data invariant；
- t05 = 增加 recheck 回退边（可循环），同时明确钉住 "rejected 不得跳
  approved"、"approved 为终态" 等非法边，hidden 用事件序列（含 recheck
  loop）验证，不只看最终单点状态；
- 无 schema / persistence / 数据 invariant；错误语义 = 非法事件拒绝。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: no
result/error: yes (event rejection)
persistence: no
multi-location obligation: no (single transition function, multi-branch)
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t05_visible_test PENDING
hidden/t05_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（recheck 为未知事件，recheck 链/loop 中断）；
- solution → hidden verifier：**PASS**（6 场景全对）；
- visible：base PASS / solution PASS（chain + jump + terminal）；
- 确定性：`T05_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
