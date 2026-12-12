# t02 MANIFEST — Result/error propagation（pilot 2）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: Result/error propagation · 领域：invoice
> posting（全新，旧套件未使用）。

## Semantic shape fingerprint（为什么不是 h09/h10 改名版）

- 核心义务：**collection 内错误聚合**——把 fail-fast 策略改为 aggregate，
  每个 invoice 都必须被验证/报告，rejection 全部计数、不静默丢弃；
- h09 = 纵向 error provenance（跨调用链保留来源）；h10 = 横向 selective
  recovery（分类 → recover/propagate）；
- t02 = 过账集合内错误的**聚合语义**（何时停止 vs 何时继续 + 总数），与
  h11（dedup/sort）和 h12（数值聚合投影）的 obligation topology 不同；
- 无 schema / persistence / state-machine；result/error 是核心语义，
  collection 是载体（特征标注 collection: yes，主义务仍是 error
  propagation）。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: no
collection semantics: yes
result/error: yes
persistence: no
multi-location obligation: no
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t02_visible_test PENDING
hidden/t02_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（mixed/multi_reason 早停、计数=1）；
- solution → hidden verifier：**PASS**（4 场景全对）；
- visible：base PASS / solution PASS（all_valid + empty）；
- 确定性：`T02_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
