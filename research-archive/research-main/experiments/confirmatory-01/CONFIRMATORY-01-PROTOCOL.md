# CONFIRMATORY-01 Protocol（preregistration）

> 状态：**FROZEN（2026-08-18）**。全部前置完成：16/16 task authoring +
> suite audit PASS + arm-purity final check PASS（AP-01 修复）+
> sensitivity（Δ_min=0.5）+ schedule freeze（seed 20260818）+
> no-model rehearsal 64/64 PASS（AP-02 修复）。**从本时刻起 64 runs 只做
> 预定义 infrastructure INVALID 处理，不做任何语义性修改**；启动 run 1
> 需要显式 GO。

## Revision log

```text
2026-08-18  v1 FREEZE-READY —— 6-blocker freeze review 关闭：
  1. arm purity audit PASS（§3.2 + CONFIRMATORY-01-ARM-PURITY-AUDIT.md）
  2. primary estimator 数学式锁死（§4，含 ties 规则）
  3. sensitivity/power 模拟 + Δ_min 决策规则（§5.1）
  4. 删除 optional futility，NO EARLY STOPPING（§3）
  5. INVALID / rerun policy 冻结（§7.1）
  6. counterbalance frozen schedule 承诺（§3.1）
  + task suite authoring 纪律（suite design §4.1/4.2/6.1/7）
  + token endpoint 口径（§Secondary efficacy）
2026-08-18  FROZEN —— suite audit PASS；arm-purity final check PASS
  （AP-01 TREATMENT docs 修复，新 canonical chash D1D91086...）；
  n=16 sensitivity 最终表（Δ_min=0.5）；schedule freeze
  （SHA C415FEDD...）；no-model rehearsal 64/64 PASS（AP-02 base_air
  hash 排序修复）；0 模型 run。
```

## 1. Primary research question

> Does the frozen compiler-owned control-plane stack improve autonomous
> verified change performance relative to the frozen RFC-0005 baseline on
> previously unseen maintenance tasks?

## 2. Arms

```text
CONTROL   v0.9-rfc0005-aep（RFC-0005 ON surface，37 tools）
TREATMENT v0.14.1-rfc0008（RFC-0005 + RFC-0006 + RFC-0007 + Layer A +
          RFC-0008，41 tools）
```

FORMAL-72 已回答"RFC-0005 单独是否足够"（不足）；本实验回答"机制分解后新增
的各层是否把那次失败修回来"。旧的 v0.8 OFF（30.6%）保留为 historical
reference，不增加第三个正式 arm（避免 +50% 成本）。

## 3. Sample design

```text
16 new held-out tasks
× 2 arms（CONTROL / TREATMENT）
× 2 reps
= 64 runs
```

- 统计单位：**task-level paired effect**（n=16），不是 64 个独立 sessions；
- 同一 task 内两 arm 的 rep 顺序 counterbalance（rep1 C→T、rep2 T→C；
  或 Latin square），固定 seed 20260818；
- **NO EARLY STOPPING（2026-08-18 修订）**：删除"optional futility"；
  64 runs 全部完成，除非 infrastructure failure（按 §7 INVALID 规则）。
- 每个 task 的 base/solution/visible/hidden 在 intervention freeze 后锁定。

### 3.1 Counterbalance：从原则到 frozen schedule

```text
task A rep1: CONTROL → TREATMENT
task A rep2: TREATMENT → CONTROL
task B:      reverse/continue counterbalance（任务间随机化，arm order 平衡）
```

64 runs 开始前生成固定 schedule：

```text
run schedule JSON（含每 run 的 task/arm/rep/order）
randomization seed（20260818）
schedule SHA-256
```

全部 freeze；运行中不得因机器负载手工调整 arm 顺序。

**Frozen schedule（2026-08-18）**：

```text
文件：research/CONFIRMATORY-01-SCHEDULE.json
seed：20260818
结构：16 tasks × 2 reps × 2 arms = 64 runs
counterbalance：per-task rep1 A→B / rep2 B→A；8 tasks CONTROL-first /
  8 TREATMENT-first（seed 决定）
SHA-256：C415FEDDFED32FF93D30ABE4D32E263C6659B2C545ED0DDA07779EBE42CA33D7
```

task 顺序（seed 20260818）：t15 t01 t07 t03 t16 t13 t06 t05 t09 t14 t12
t04 t08 t10 t02 t11。

## 3.2 Arm purity（必须先 PASS）

`CONFIRMATORY-01-ARM-PURITY-AUDIT.md`：**PASS（2026-08-18）**。CONTROL
（`97c88fd`）↔ TREATMENT（`f54155f`）差异 = frozen stack + 必要 plumbing，
ast/check/codegen/parser/runtime 零改动。freeze 时机械 gate：

```text
git diff --exit-code 97c88fd f54155f -- alva/src/ast.rs alva/src/check.rs
  alva/src/codegen.rs alva/src/s_expr.rs  → 必须为空
```

**Final check（2026-08-18，Gate 1）**：incident **AP-01**（TREATMENT
agent-facing docs 缺陷，pre-run 发现）修复后重跑 PASS——CONTROL 37 /
TREATMENT 41 / common 37-37 / additions exactly 4；doc↔registry 41=41、
missing 0、extra 0；新 canonical doc chash `D1D91086...` 冻结，旧
`87D0FD46...` SUPERSEDED。详见
`capability-suite/confirmatory-01/CONFOUND-ARM-PURITY-DOCS.md` 与
`CONTROL-PLANE-STACK-FREEZE.json`（incidents.AP-01）。

## 4. Outcome hierarchy

### Primary

```text
AVCR（task-level：hidden verifier PASS + build ok）
```

**Primary estimator（数学唯一，预注册）**：

```text
task i:
  C_i = mean(control rep1, control rep2)   ∈ {0, 0.5, 1}
  T_i = mean(treatment rep1, treatment rep2) ∈ {0, 0.5, 1}
  d_i = T_i - C_i
Δ = mean(d_i), i = 1..16
```

- 检验：exact task-level sign-flip / randomization test（配对的 n=16，
  H0: Δ ≤ 0 vs H1: Δ > 0，单侧，α=0.05）；
- **ties 规则（预注册，freeze 时不再改）**：d_i = 0 的 task 保留在 n=16
  中，其 sign flip 不改变检验统计量（permutation 分布对该 task 退化，
  贡献恒为 0）；不随机分配 ties、不事后剔除、不把 ties 计为任一方向；
  报告 n_nonzero = 非零 d_i 的 task 数，作为 sign test 敏感度参考。
- 报告：Δ 点估计 + 精确置信/置换区间；**不把 64 sessions 当 n=64**；
- 允许的 estimator 与检验在 freeze 前锁定，事后不可换。

### Secondary efficacy

```text
task coverage（obligation 完成度，若 verifier 可分解）
replicate reliability（同 task 同 arm 2 reps 的一致率）
time / wall-to-green
token consumption：
  input tokens / output tokens / total tokens
  tokens-to-first-valid-mutation
  tokens-to-first-commit
  tokens-to-green
```

**Token endpoint 口径（预注册）**：

```text
input_tokens / output_tokens / cached_input_tokens(if exposed)
total_billable / total_reported tokens
tokens-to-first-valid-mutation / first-commit / visible-green
total tokens / run
```

若 provider/runtime 缺失某字段：**missing secondary data 不触发 rerun**。
原始 session/meta 永远 authoritative；extractor 修 bug 后对两 arms 用同一
规则重解析（该纪律已由 RFC-0006 extractor bug 验证过）。

### Mechanism（解释用，不参与 efficacy verdict）

```text
UNKNOWN_TOOL
ENTITY_NOT_FOUND
create_* guessing
binary probing
construction usage / success rate
capability queries（describe_capability / list_capabilities）
operand/handle failures（OPERAND_* / ENF）
aborts / checks / AEP ops
first valid mutation / first commit
```

## 5. 判定规则

- **confirmatory 成功与否由 primary endpoint（AVCR task-level paired
  effect）决定**；mechanism 再漂亮也不能改写 efficacy verdict；
- mechanism 用于解释为何成功/失败；
- token/reliability 显著改善但 AVCR 持平 → 有价值的 secondary result，
  但**不得冒充 primary efficacy success**。

## 5.1 Sensitivity / power analysis（零 token，2026-08-18 最终版）

模型：task-level，2 reps/arm/task → `C_i`, `T_i` ∈ {0, 0.5, 1}，
`d_i = T_i − C_i`；exact sign-flip（单侧 α=0.05，ties 保留，d=0 贡献
恒 0）；`p_C ~ Uniform(0.1, 0.6)`（FORMAL-72 控制基线 ~0.31 附近），
`p_T = min(1, p_C + Δ)`。60,000 次 Monte Carlo / Δ。

**n=16 对不同真实 effect size 的 detection probability**：

```text
Δ = +0.125 → power 0.190
Δ = +0.25  → power 0.558
Δ = +0.375 → power 0.895
Δ = +0.5   → power 0.993
```

n=24 参考（sd 扩展规则）：

```text
Δ = +0.25  → 0.759
Δ = +0.375 → 0.982
Δ = +0.5   → 1.000
```

高基线场景（`p_C ~ Uniform(0.3, 0.8)`，n=16）：

```text
Δ = +0.25  → 0.603
Δ = +0.375 → 0.914
Δ = +0.5   → 0.990
```

### Δ_min 决策（有意设定，2026-08-18 复核确认）

```text
Δ_min = 0.5：primary go/no-go 门槛。
  含义：平均每 task 提升 0.5 个 rep（如 16 task 中约 8 个各 +1 rep）——
  在 AVCR 的 0/0.5/1 粒度下是"可实际观察并可信"的改善幅度；
  n=16 检测概率 ≥99%（本模型），远高于 85% 阈值。
Δ = 0.375 仅为 secondary sensitivity（n=16 下 89.5% 检测概率），
  不作为 go/no-go 门槛。
pilot（前 2 个新 task，只看 sd 估计，不看 agent 表现）：
  sd ≤ 0.4 → 保持 n=16
  sd > 0.4 → 扩 task breadth 到 n=24（24×2×2 = 96 runs），
    仍保持 Δ_min = 0.5
```

task 数 > rep 数：以 task 为统计单位，不靠加 rep 补 power。模拟脚本：
`/tmp/sens_sched2.py`（零模型，服务器运行；结果与上述一致）。

## 6. 统计分析（预注册）

- 主分析：task-level paired difference（TREATMENT AVCR − CONTROL AVCR），
  n=16；报告点估计 + §4 锁定的 exact sign-flip / randomization test
  （含 ties 规则）；**不提供 sign test / Wilcoxon 等替代检验的选择**；
- 缺失/INVALID：单实例 INVALID HARNESS 按预注册重跑该实例；global harness
  defect → 修复 → bump harness → 整个 confirmatory 重跑；
- 不做 64-session 独立样本分析作为主结论。

## 7. Validity / invalid rules

沿用冻结 harness 规则：

```text
VALID：machinery 正确，无论 agent 结果（FAIL/0 commit/timeout 都算）
INVALID_HARNESS：wrong binary/hash、wrong docs、source leak、verifier leak、
  container/network mismatch、gateway 无法启动、hard cap 失效、workspace 非
  frozen base、日志缺失、host verifier crash
```

### 7.1 INVALID / rerun policy（冻结，不临场判断）

```text
Harness intact + timeout            → VALID FAIL
Harness intact + build failure      → VALID FAIL
Hidden verifier FAIL                → VALID FAIL

Infrastructure defect / wrong binary / wrong mount / wrong docs /
model invocation path corrupted     → INVALID
  → preserve evidence
  → incident record
  → rerun same task/arm/rep

Never rerun because an agent trajectory looked strange or poor.
```

exclusion 必须建立在**不依赖 outcome 的 infrastructure reason** 上。
global harness defect → 修复 → bump harness → 整个 confirmatory 重跑。

## 8. Confound control

- 两 arm 用同一 image/model/prompt/timeout/isolation（见
  CONTROL-PLANE-STACK-FREEZE.json）；
- workspace 每 run fresh；hidden verifier host-only；
- 任务 authoring 不接触旧 failure trace（见 suite design）；
- 不做任何干预变更；A1 保持 default-off。

## 9. 分支决策（结果后）

```text
A. AVCR 明显提高 → frozen stack efficacy supported；看 residual failure
   决定是否进入 A1

B. AVCR 未明显提高但机制仍明显改善 → 不立即开发；对新失败 session 做
   第二轮 mechanism decomposition

C. AVCR / mechanism 都退化 → 检查 stack interaction / intervention
   interference
```

## 10. 冻结前必须完成的步骤（全部零模型）

```text
1. CONTROL-PLANE-STACK-FREEZE.json ✅
2. 全新 held-out task suite 设计 + authoring（16 tasks）
3. 每 task：base visible PASS / hidden FAIL；solution hidden PASS
4. verifier / contamination audit
5. no-model mechanical rehearsal（runner + hashes + mounts）
6. freeze experiment（本 protocol 转 FROZEN）
    ↓
真正开始花模型 token（64 runs）
```

## 11. A1

不开发 `inspect_change_impact` / change completeness。若 full stack 后出现
"grounding/construction/capability/mutation/check 全 clean 但 hidden FAIL"
且在新 held-out tasks 重复出现，A1 才获得独立 confirmatory evidence，届时
再重开该阶段。
