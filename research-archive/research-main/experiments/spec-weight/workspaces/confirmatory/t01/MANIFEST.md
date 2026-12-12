# t01 MANIFEST — Public API evolution（pilot 1）

> 状态：**AUTHORING_IN_PROGRESS（2026-08-18）· self-test 通过后置
> AUTHORING_FROZEN**。Shape: public API evolution · 领域：courier / parcel
> quoting（全新，旧套件未使用）。

## Semantic shape fingerprint（为什么不是 h01/h02 改名版）

- 核心义务：**公共 API 签名演化 + 多消费点传播**——`quote` 增加必选
  `speed` 参数，3 个消费点各自按服务语义传值；
- h01 = 增加 selection policy（行为逻辑，无签名变化）；h02 = 单函数返回
  契约 bool → status result（返回类型变化，2 消费点消费新类型）；
- t01 = 参数 threading（1 → 3）+ speed 分支逻辑；返回 record 形状不变，
  输出格式不变；义务站点是**调用点**而非返回消费点；
- 无 schema / persistence / state-machine / collection 聚合义务
  （overnight_total 的求和是既有的，不是本任务引入）。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: yes
collection semantics: no
result/error: no
persistence: no
multi-location obligation: yes (3 call sites)
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  PENDING
base AIR export          PENDING
base-src（author-only）  PENDING
solution/（oracle）      PENDING
visible/t01_visible_test PENDING
hidden/t01_verifier.py   PENDING
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（express/overnight 仍按 zone fee 计）；
- solution → hidden verifier：**PASS**（4 场景全对）；
- visible：base PASS / solution PASS（standard + empty）；
- 确定性：`T01_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。
