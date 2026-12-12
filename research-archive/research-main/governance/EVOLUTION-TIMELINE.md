# Alva 演化时间线与研发路线

> 整理日期：2026-08-22 · 当前版本：**v0.14.1-preview.2**
> 本文按「版本 → 实验 → 语言演进路线」三条轴整理，供下一步规划使用。
> 数据来源：alva-core / alva-research / alva-research-private 三个仓库的
> 提交历史、tag、冻结文档与本地证据档案。

## 1. 当前状态（2026-08-22）

| 仓库 | 可见性 | 角色 | 最近事件 |
|---|---|---|---|
| `zkidp/alva-core` | PUBLIC | 主产品：compiler / AIR / AEP / MCP / plugins / examples / tests / release | v0.14.1-preview.2；PR #6–#15 合并（2026-08-21） |
| `zkidp/alva-research` | PRIVATE（评审期） | 研究/evidence：CONFIRMATORY-01、LANGUAGE-EVIDENCE-01、治理、时间线 | 证据冻结（2026-08-19/20） |
| `zkidp/alva-research-private` | PRIVATE | SANER 2027 投稿工作区、匿名产物、public-surface 归档 | PR #3 归档合并（2026-08-21） |

当前产品线 = 冻结的控制面栈（RFC-0006 / RFC-0007 / Layer A / RFC-0008，
v0.14.1）+ 公开发行通道（MCP server、Codex plugin、Claude Code plugin、
CLI-first skill）。

## 2. 语言演进路线（RFC 轴）

> 驱动原则（v0.8 起固化）：`workload → recurring friction → minimal
> abstraction → regression/workload 验证 → accept / defer / reject`。
> 新能力必须由真实 workload 的独立复现证据触发，不"找事情做"。

| RFC | 主题 | 状态 | 归属版本 | 证据 |
|---|---|---|---|---|
| RFC-0001 | Record Update（partial record update） | **ACCEPTED** | v0.8 | 语义 T1–T14 + 旧回归 + 跨 workload（Workflow/Build）replay；clean replay before 1/3 → after 3/3 |
| RFC-0002 / AEP-0001 | Schema Change Impact（inspect_change_impact / inspect_schema_gaps） | v0.1 IMPLEMENTED / **DRAFT（未 accepted）** | v0.8 | qualification only（n=1/格）；正式验证 deferred 到 confirmatory 阶段 |
| RFC-0003 | Collection/Query（vec contains/any/all/find） | **ACCEPTED** | v0.8 | 全链路回归 + AEP create_query + 跨 workload replay（Build/Workflow 全绿） |
| RFC-0004 | Structural Authoring / Delimiter Robustness | **DRAFT（设计，不实现）** | — | GAP-CS-006：三独立 workload（Workflow + Queue + Log） |
| RFC-0005 / AEP-0002 | Intent → Applicable Semantic Operations（Grounded Semantic Programming Interface） | **IMPLEMENTED**（v0.9 基线） | v0.9 | cold-start（Queue/Log）+ maintenance（M1/M2/M3）；FORMAL-72（72 runs） |
| RFC-0006 | Typed Construction | **IMPLEMENTED** | v0.14.1 | CONFIRMATORY-01 treatment 栈的一部分 |
| RFC-0007 | Typed Semantic Operand Grounding | **IMPLEMENTED** | v0.14.1 | 同上 |
| Layer A | Semantic Handle Canonicalization（无 RFC 号） | **IMPLEMENTED** | v0.14.1 | 同上 |
| RFC-0008 | Contract：alias（可执行拼写）vs synonym（authoritative 修正） | **IMPLEMENTED** | v0.14.1 | CONFIRMATORY-01 冻结（f54155f） |
| RFC-0009-class | wiring API / change-impact API / verification guard / 新 construction primitive / A1 change-completeness | **GATED**（evidence-bound） | — | 需 ≥3 个独立任务 + 同一失败形态 + compiler-known 信息 + 可量化成本 + 现栈无法覆盖 |

## 3. 版本时间线

### v0.5 → v0.6 → v0.6.1（2026-08-06 ~ 08-07）— 架构奠基

- v0.5：AIR（authoritative typed graph）+ AEP + views + holes（Source-less
  Typed Program Construction，`a7b0ea6`）
- v0.5.1：AIR Integrity and Authority Hardening（`1d689bb`）
- v0.5.2：AIR Adversarial Safety + v0.6 Agent Runtime + A/C experiment
  harness（`0bb322c`）
- v0.6：冻结任务集 t01–t08 + 隔离 agent runner + t05 A/C pilot；commit 前
  全语义检查；high-level AEP 工具（`9c41a98` / `42d9ab1` / `015d2e7`）
- v0.6.1：**Experiment 1：8×2×5 正式隔离实验（79/80 PASS）**；论文
  v0.1→v0.5；**Experiment 2：48 runs 两模型复现**；两轮分析完成
  （`668c8e4` / `b9514ca` / `df988c7`）

### v0.7（2026-08-09）— SANER 论文产物线

- 跨模块 result / enum codegen 修复（`0eebad9`）、result 探测改为函数签名
  类型化（`cd30061`）
- README 改为 AIR/AEP agent-oriented 框架；`paper/` 在双盲评审期间移出公开
  main（`37b0bc6`）
- tag：`v0.7-public-snapshot`；论文产物归档：
  `alva-v0.7-two-model-paper-artifact`（私有）

### v0.8（2026-08-11 ~ 08-12）— 语言 batch + Capability Suite

- RFC-0001 / RFC-0003 ACCEPTED；RFC-0002 v0.1 实现；RFC-0004 仅设计；
  **feature gate 关闭**（`v0.8-language-batch`，2026-08-11）
- Capability Suite v0.1：cold-start（Queue/Log）+ maintenance（M1/M2/M3）
- CS-002（discarded `Ok`/`Err` → E0282）compiler correctness bug 修复；
  baseline v0.8.1（`v0.8-capability-baseline-1`，2026-08-12）
- 发现阶段结论：语义 control plane 消除 delimiter 类错误，但 operation
  grounding 摩擦把 agent 推出 control plane → 分层瓶颈：
  **RFC-0005（怎么操作）→ A1（还必须改哪里）**

### v0.9（2026-08-13）— RFC-0005 基线

- Grounded Semantic Programming Interface：entity resolution / applicable
  operations / operation schema introspection / structured recovery hints
- tag：`v0.9-rfc0005-aep`

### FORMAL-72（2026-08-14 ~ 08-16）— 72-run 前置 confirmatory

- 设计：12 held-out 任务（h01–h12）× OFF/ON × 3 reps = **72 runs**
- 回答："RFC-0005 单独是否足够" —— **不足**（h01–h04 24/24 hidden
  verifier FAIL；h05–h12 混合）
- 原始证据（meta / sessions / logs / SHA256SUMS）：本仓库 `formal-72/`；
  服务器 provenance `~/replay`

### v0.14.1（2026-08-17 ~ 08-21）— 控制面栈 + 发行通道

- RFC-0006 / RFC-0007 / Layer A / RFC-0008 实现并冻结（`f54155f`，
  2026-08-18）
- **CONFIRMATORY-01：64-run 预注册实验（CONTROL v0.9 vs TREATMENT
  v0.14.1）**，冻结于 2026-08-19/20；tag：
  `confirmatory-01-control-v0.9` / `confirmatory-01-treatment-v0.14.1`
- v0.14.1-preview.1 / preview.2（2026-08-21）
- 发行通道：ALVA MCP semantic server（PR #8）、CLI-first skill（#7）、
  Codex plugin（#10）、Claude Code plugin（#11）、marketplace 分发规划（#12）
- 公开面清理（#13）+ README 落地页/视觉系统（#14/#15）

## 4. 实验编年（实验轴）

| 实验 | 时间 | 设计 | 结果 | 证据位置 |
|---|---|---|---|---|
| Experiment 1（两模型论文） | 08-06~07 | 8×2×5 正式隔离实验 | 79/80 PASS | alva-luna-paper-artifact（私有） |
| Experiment 2（两模型论文） | 08-07 | 48 runs 两模型复现 | 完成，论文 v0.5 | alva-v0.7-two-model-paper-artifact（私有） |
| Capability Suite v0.1 / baseline v0.8.1 | 08-11~12 | cold-start（Queue/Log）+ maintenance（M1/M2/M3） | 发现 grounding 瓶颈；CS-002 修复 | capability-suite/ + v0.8-EVIDENCE-SUMMARY.md |
| **FORMAL-72** | 08-14~16 | 12 tasks × OFF/ON × 3 = 72 runs（RFC-0005） | RFC-0005 单独不足 | 本仓库 `formal-72/` |
| **CONFIRMATORY-01** | 08-18~20 | 64 runs CONTROL(v0.9) vs TREATMENT(v0.14.1)，预注册 seed 20260818 | **primary 未支持**：AVCR 0.625→0.6875（Δ=+0.0625，p=0.3125，Δ_min=0.5）；但 tokens −28%、wall −30%/−62%、UNKNOWN_TOOL −73%、first-commit −35%，覆盖率 0.861→0.867 | 本仓库根目录（FROZEN，2026-08-19/20） |
| **LANGUAGE-EVIDENCE-01** | 08-16~20 | JSV-L1..L5；01A validator（250/250）、01B 跨语言基线（Rust/Go/TS/Python × 34/34）、01C token 补充 | **FROZEN**；NEXT PHASE: PAPER WRITING | `language-evidence-01/` |

## 5. 治理（已冻结）

- **RESEARCH-GOVERNANCE**（2026-08-19/20 冻结）：没有新 evidence packet
  不允许任何语义能力工作（wiring API / change-impact API / verification
  guard / 新 construction primitive / A1 / RFC-0009-class）。
  Reopen gate：≥3 独立任务 + 同一失败形态 + compiler-known 缺失信息 +
  可量化成本 + 现栈无法覆盖。
- **LANGUAGE-EVOLUTION-GOVERNANCE**：语言成熟度轨道，agent exposure
  重新门控。

## 6. 下一步（基于冻结证据）

1. **Semantic integration correctness（I1–I4）**：CONFIRMATORY-01 的
   closing verdict 指向的下一个研究目标——先做 evidence-driven 分解，
   **不直接开新 RFC**（零 token 证据已在 `SEMANTIC-INTEGRATION-EVIDENCE.md`
   与 `analysis/` 就位）。
2. **论文写作**：01C 已冻结，进入 SANER 2027 paper writing 阶段（私有仓库）。
3. **A1 / change-completeness**：**不提升**为下一干预；只有新独立证据满足
   reopen gate 才考虑。
4. **语言 feature（generics / async / closures…）**：仍被 feature gate 关闭，
   由 workload 证据驱动。
5. **held-out 状态**：CONFIRMATORY-01 suite 发布解读后视为 **不再
   held-out**，未来评估需新 suite。
