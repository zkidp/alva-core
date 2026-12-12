# t10 MANIFEST — Behavior-preserving restructuring（wave 4）

> 状态：**AUTHORING_FROZEN（2026-08-18，self-test 全绿后置位）**。
> Shape: behavior-preserving restructuring · 领域：exam grading（全新，
> 旧套件未使用）。

## Semantic shape fingerprint（为什么不是 t08 复制版）

- 核心义务：**结构重组但完整 observable behavior 保持 + 新 list API
  必须复用同一规则**——单题行为在 0/1/3/4/6/7 全边界不变，batch 每行等级
  必须与共享规则一致（重新实现边界会在 hidden 分叉）；
- t08 = semantic organization change + 新 obligation（critical severity）；
  t10 = 纯 restructuring + 新 list caller，原单题行为严格保持；
- verifier 不查 AST：list 输出与共享规则的一致性就是复用证据；
- 无 schema / persistence / state-machine / 错误语义。

## 特征标注（非 mechanism 标注）

```text
cross-module: no
public API: yes (new score_all API)
collection semantics: yes (list)
result/error: no
persistence: no
multi-location obligation: no (single shared rule)
backward compatibility: yes (single-item behavior preserved)
```

## Complexity descriptors（wave 4 起记录，仅供异质性分析，不参与 verdict）

```text
modules: 1
semantic entities touched: Answer / level_of / score_one / score_all (4)
cross-module: no
schema change: no
control-flow change: no (rule unchanged, reorganized)
collection semantics: yes
persistence: no
multi-location obligation: no
backward compatibility: yes
```

## 资产与冻结 hash（SHA-256，self-test 后回填）

```text
TASK.md                  88775E042F18CD1EFB466F84FA227CA810BB3C01D1169BB086503993D2881AED
base AIR export          E23004BD822ED600B1B632B3A7A0260AB7723EB7216E1C8A82144E47FF81D19E
base-src（author-only）  482343355228AAF9AC2926BED67D710B10D26861A0656DB6B6BA6D7D42675D89
solution/（oracle）      D33ABA196D4BB6BDC47FD9C3DF0519F56E9C22691B80CA303B95C7932743B7CD
visible/t10_visible_test 992381EE6967D4A7E4AB4DC2C15E75F5C2937736867E25EBFFB4B35D4ACAE68A
hidden/t10_verifier.py   428721B9BCB708B694E3D6A2E643C5398DAF6910B0112CF2F907C2AE46EA8FC5
canonical AEP_TOOLS      CONTROL heldout-rfc0005 docs（E4F489C5...）
                         TREATMENT heldout-capability-catalog docs（87D0FD46...）
```

## Self-test 门槛

- `alva project check`（base + solution，CONTROL 与 TREATMENT binary）：PASS；
- base → hidden verifier：**FAIL**（无 score_all → all 场景 unknown）；
- solution → hidden verifier：**PASS**（3 场景全对）；
- visible：base PASS / solution PASS（single + edge）；
- 确定性：`T10_SCENARIO` 显式驱动；无 wall-clock；
- verifier 行为-only：不检查 module 布局 / helper 名 / AIR 结构。

## Self-test 证据（2026-08-18，TREATMENT binary v0.14.1 + CONTROL v0.9）

```text
base check/build        : PASS（两 binary）
solution check/build    : PASS（两 binary）
visible base            : PASS（single + edge）
hidden base             : FAIL（all 场景 unknown：无 list API）✓ 期望
visible solution        : PASS
hidden solution         : PASS（3 场景 + V4）
air export（两 binary） : PASS；导出 AIR 在两 binary 下均可 build
```

## Verifier quality audit（§6.1，三类 mutation 术语）

```text
negative obligation mutation   : level 边界 total<4→total<3 → hidden FAIL
non-target behavioral mutation : edge fixture e4 答案改变 → hidden FAIL
behavior-preserving/unobservable: level if 链等价重排（7→full/>=4→mid/>=1→low/else none）
                                 → hidden PASS
base visible PASS + hidden FAIL / solution PASS / 确定性 / 不泄漏 : ✓
```
