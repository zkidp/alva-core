# Control-Plane Evidence Overview — RFC-0005 → RFC-0008 + Layer A

> 类型：**research/engineering map**（非 RFC、非新增 intervention）。
> 状态：**Control-plane discovery/construction phase: FROZEN（2026-08-18）**。
> 目的：把 RFC-0005→0008 + Layer A 的完整证据链归档为一条可追溯逻辑；
> 不改变代码、不改变 claim、不新增 feature。所有数字来自已冻结的
> mechanism datasets / replay / diagnostic 记录。

## 1. Executive summary

起点是 **FORMAL-72 的预期失败**：

```text
RFC-0005 OFF: 11/36 = 30.6%
RFC-0005 ON :  5/36 = 13.9%
```

方向与假设相反——operation discovery 机制在工作（ON 大量使用
resolve/applicable/describe），但没有传导为 AVCR 提升。随后没有继续堆
feature，而是通过 session mechanism analysis 逐层定位 failure signature，
每一层干预都由新数据导出：

```text
FORMAL-72 → mechanism analysis → constructability gap → RFC-0006
→ operand/revision friction → RFC-0007 → representation friction → Layer A
→ residual capability probing → RFC-0008
```

当前 stack：

```text
RFC-0005  Operation grounding           ✅（grounding improves；efficacy 假设失败）
RFC-0006  Semantic constructability     ✅（8-run mechanism GO）
RFC-0007  Operand robustness            targeted ✅（controlled replay PASS；
                                          naturalistic INCONCLUSIVE）
Layer A   Handle canonicalization       ✅（112-case replay GO）
RFC-0008  Capability discovery          ✅（mechanical GO + C01/C02 GO）
```

核心叙事不是"feature development history"，而是
**evidence-driven progressive control-plane decomposition**：

> 每一次新增 compiler-owned control-plane capability，都来自一个被实际
> trajectory 观察到、机械验证过、并且可明确消除的 agent failure signature。

## 2. Evidence timeline

```text
FORMAL-72（RFC-0005 OFF/ON；假设未转成 AVCR）
  ↓ mechanism analysis：operation discovery works，但 constructability 未解
RFC-0005 operation discovery
  ↓ constructability gap（create_* guessing / binary probing）
RFC-0006 typed semantic construction（8-run mechanism GO）
  ↓ operand/revision friction（ENF 上升、D02 9× stale parent retry）
RFC-0007 semantic operand grounding（controlled D02 replay PASS）
  ↓ representation friction（H1/H3 display/hash/path 形式）
Layer A handle canonicalization（112-case replay GO）
  ↓ residual capability probing（P4 builtin/operator 词表）
RFC-0008 compiler-owned capability discovery（mechanical + C01/C02 GO）
```

## 3. 每层统一模板

### RFC-0005 — Operation grounding

- Observed failure：UNKNOWN_TOOL / operation guessing（agent 不知道有哪些合法
  操作与实体）。
- Evidence：FORMAL-72 mechanism（ON discovery calls 高、UNKNOWN_TOOL 中位
  下降）；cold-start + maintenance machine-path。
- Hypothesis：intent → 可发现合法 operation 能降低 grounding 成本。
- Intervention：resolve_entity / applicable_operations / describe_operation
  + structured recovery hints。
- Mechanical validation：无独立 replay（当时未做）。
- Naturalistic validation：FORMAL-72（held-out efficacy 实验）。
- Verdict：**grounding improves；efficacy failure-as-implemented**（ON AVCR
  13.9% < OFF 30.6%）。
- 不 claim：AVCR 提升。

### RFC-0006 — Semantic constructability

- Observed：visible semantic vocabulary > constructible vocabulary
  （create_fold/create_ok/... guessing、binary probing）。
- Evidence：RFC-0005 后 h05/h10/h11/h12 mechanism baseline。
- Hypothesis：compiler 需要把"如何合法构造"暴露给 agent。
- Intervention：describe_construction + construct_expression（ConstructionSpec
  registry 单一事实源、先 validate 后 materialize）。
- Mechanical validation：112 项 compiler 回归（C1–C16 + record/fold/veclit
  等 success paths）。
- Naturalistic validation：8-run mechanism diagnostic。
- Verdict：**GO**（create_* guessing 0/8、UNKNOWN_TOOL −58~−87%、ops/aborts/
  checks 大降、wall-to-green −55~−85%、construct success 0.75–1.0、unsupported
  kind 0；hidden 8/8 仅 observation）。
- 不 claim：AVCR efficacy（confirmatory NOT CLAIMED）。

### RFC-0007 — Operand robustness

- Observed：child revision/operand 解析摩擦（ENF 上升、D02 同一 stale parent
  连续 9 次重试）。
- Evidence：D01–D08 ENF 分类（operand 12.5%、exploration 79%）。
- Hypothesis：stable semantic handle + call-time current-graph resolution
  能把"重复失败/重新寻找"变成一次结构化 resolution。
- Intervention：candidate_bindings current_revision + semantic_handle、
  OPERAND_NOT_FOUND/AMBIGUOUS/STALE/TYPE_MISMATCH、统一内部 resolver。
- Mechanical validation：controlled D02-shape replay **PASS 8/8**。
- Naturalistic validation：F01–F04 **INCONCLUSIVE**（exposure 不足；机械
  interface 缺陷已修并重跑）。
- Verdict：targeted robustness improvement；**naturalistic INCONCLUSIVE +
  controlled PASS 并存**。
- 不 claim：AVCR efficacy；不 claim naturalistic GO。

### Layer A — Handle canonicalization

- Observed：同一实体多种表示（display/qualified/id/hash/path）导致 ENF。
- Evidence：112 条历史 entity-ENF 分类（H1/H3 占 40%+）。
- Hypothesis：确定性 representation normalization 可吸收大部分 ENF，
  且不越界成语义猜测。
- Intervention：normalize_handle + canonical_entities + resolve_canonical
  （严格 0/1/>1；E_AEP_ENTITY_KIND_MISMATCH 保留 NAVIGATION）。
- Mechanical validation：112-case replay **GO**（HYGIENE 67/67、NAVIGATION
  16/16 保留、0 false positive、真未知 ~2–4）。
- Naturalistic validation：无独立 runs（行为面由 RFC-0008 诊断覆盖）。
- Verdict：**GO**（hardening）。
- 不 claim：AVCR efficacy；不 claim 语义搜索。

### RFC-0008 — Capability discovery

- Observed：builtin/operator binary probing（P4；operator-set 25 + sort 12
  占 77%；avg 5.33 guesses/intent）。
- Evidence：P4 48 probes/12 runs（85% exists-YES、15% 负知识）。
- Hypothesis：compiler-owned canonical capability vocabulary + authoritative
  absence 能替代 strings probing。
- Intervention：describe_capability + list_capabilities（alias vs declared
  synonym 严格区分；无 fuzzy；无 applicability）。
- Mechanical validation：catalog probe **GO 6/6**（41/41 exists-YES 一次
  lookup、负知识确定、0 false pos/neg、压缩 48→23）。
- Naturalistic validation：C01/C02 **GO**（catalog 被采用、P4 probing ≈0、
  synonym probing 0、无新 churn；phase-2 按规则不跑）。
- Verdict：**mechanism GO；efficacy NOT TESTED**。
- 不 claim：AVCR efficacy；不 claim applicability。

## 4. 总表

| 层 | 原 failure signature | Intervention | 验证 | 状态 |
|---|---|---|---|---|
| RFC-0005 | UNKNOWN_TOOL / operation guessing | operation discovery | FORMAL-72 | grounding improves，efficacy failure-as-implemented |
| RFC-0006 | constructability guessing | typed construction | 8-run mechanism diagnostic | mechanism GO |
| RFC-0007 | stale/operand retry | semantic operand grounding | naturalistic INCONCLUSIVE + controlled replay PASS | targeted robustness |
| Layer A | handle representation ENF | canonicalization | 112-case replay | GO |
| RFC-0008 | builtin/operator binary probing | capability catalog | mechanical GO + C01/C02 | mechanism GO |

## 5. Failure signatures already eliminated / reduced

```text
create_* guessing                → 0（RFC-0006）
P1/P2 probing                    → nearly eliminated（RFC-0005/0006）
constructability churn           → strongly reduced（ops/aborts/checks ↓）
handle hygiene ENF               → mechanically absorbed（Layer A）
capability P4 probing            → ≈0 in exposed diagnostic runs（RFC-0008）
```

重点是：**哪些 agent failure behaviors 因此不再需要**，而不是"增加了哪些
API"。

> **历史范围说明**：上表中的 `→ 0` / `≈0` 是 **diagnostic 阶段（RFC-0006
> 8-run / RFC-0008 exposed diagnostic）的观察**，不是 confirmatory 中的
> 绝对零。CONFIRMATORY-01（64-run，新 held-out suite）中 TREATMENT 的
> `create_* guessing` 每 run 均值已降至 0.125（CONTROL 1.03，−88%），
> 但仍非 0；capability probing 也仍有少量残余（G5 2 例）。如需把本节
> 表述用于 confirmatory 结论，请以
> `CONFIRMATORY-01-FINAL-INTERPRETATION.md` / `MECHANISM-AGGREGATE.json`
> 的确认数字为准。

## 6. Residual friction / deliberately deferred

```text
Entity navigation
  → evidence too weak for standalone RFC（H4 真未知 ~2–4/112）

Run-graph identity cut 2
  → backlog（触发条件：真实 trajectory 再次出现 run-created entity/revision
    → repeated ENF/re-resolution → 可测 churn）

Applicability discovery（C3）
  → evidence = 0

Builtin applicability / type-specific recommendations
  → not justified

A1 / change completeness
  → deferred

End-to-end efficacy
  → unresolved until future held-out confirmatory
```

## 7. Evidence levels（严格区分）

| 层 | Mechanical validation | Controlled replay | Naturalistic mechanism diagnostic | Held-out efficacy |
|---|---|---|---|---|
| RFC-0005 | — | — | FORMAL-72（失败） | FORMAL-72（失败） |
| RFC-0006 | 112 checks | — | 8-run **GO** | NOT CLAIMED |
| RFC-0007 | 20 checks | **PASS 8/8** | **INCONCLUSIVE** | NOT TESTED |
| Layer A | **GO**（112-case） | — | — | NOT TESTED |
| RFC-0008 | **GO 6/6** | — | C01/C02 **GO** | NOT TESTED |

不得把 RFC-0007 的 controlled PASS 压缩成 naturalistic GO；不得把 RFC-0008
的 mechanism GO 写成 efficacy claim；RFC-0006 的 hidden 8/8 只是 observation。

## 8. 最终理论图

```text
              Agent intent
                   │
                   ▼
        Entity / identity grounding
          RFC-0005 + Layer A
                   │
                   ▼
           Operation grounding
               RFC-0005
                   │
                   ▼
        Semantic constructability
               RFC-0006
                   │
                   ▼
          Operand robustness
               RFC-0007
                   │
                   ▼
             Mutation
                   │
                   ▼
        Change completeness
              A1 — deferred
                   │
                   ▼
        Verification coverage

横向 supporting control-plane service：
        Language capability discovery — RFC-0008（不在必经链上）
```

## 9. Freeze declaration

> **Control-plane discovery/construction phase: FROZEN（2026-08-18）**

冻结范围：RFC-0005、RFC-0006、RFC-0007、Layer A、RFC-0008 作为当前
**frozen intervention stack**。不再因残余 probe 追加 RFC。

重新打开 stack 的门槛（否则一律 backlog）：

```text
1. 新的 held-out evidence（非设计集）；
2. 明显重复的 failure signature；
3. compiler 已知而 agent 不可见的信息；
4. measurable cost；
5. 现有 layer 无法覆盖。
```

大规模 held-out confirmatory 只负责未来回答"整个 intervention stack 是否
提高端到端 efficacy"，不再用于决定单个 capability 是否应该存在。
