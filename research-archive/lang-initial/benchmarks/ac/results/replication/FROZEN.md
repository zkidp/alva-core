# alva-v0.7-replication-artifact — clean-harness replication 冻结清单

第二轮实验目的（**不是**独立复现第一轮全部结论，而是工程性复现）：

> 验证消除已知 harness defect（gateway 自举）与通用协议摩擦
> （error_code / 短前缀 / stale→latest / candidates / 一次给足结构）后，
> 结构化编辑的成本是否下降、正确率是否保持。

## 与第一轮（alva-v0.6.1-paper-artifact）的差异

- 协议：AEP `0.7-replication`（error_code、短前缀解析、stale→latest、
  entity candidates、inspect_entity 参数兼容）；
- 入口：gateway 自动启动（镜像 chmod 修复）且失败即退出——不再允许
  Agent 自举 gateway；
- 其余条件与第一轮一致：同任务集（t01–t08）、同 prompt 结构、同主机、
  同模型（deepseek-v4-flash）、同隔离（无仓库挂载 / relay-only）、
  同 verifier；A/C 都跑。

## 实验身份

| 字段 | 值 |
|---|---|
| 编译器 | alva musl release SHA-256 前缀 `9146d00e…` |
| Agent 镜像 | alva-ac-agent:local digest 前缀 `4075465e…` |
| runner | host_runner.py SHA-256 `db89c84a…`（与第一轮相同，未改动） |
| 主机 | ip-172-31-8-230 |
| 模型 | deepseek-v4-flash |
| 交错种子 | 20260807（与第一轮相同，便于对照） |
| 运行量 | 8 × 2 × 3 = 48（视结果决定是否补齐 n=5） |

## 资格验证（qualification v2，本 artifact 冻结前）

t01/t05 × A/C 各 1 次：4/4 通过 hidden verifier；gateway 异常 0/4；
隔离自测 8/8 PASS；C 模式 wall 已较第一轮中位下降
（t01 357→100s，t05 324→116s）。

## 文件

- `results/replication/`：运行结果（48 次）+ 最终分析（复现后生成）
- 代码/协议：git tag `alva-v0.7-replication-artifact`
- 分析：复用 `benchmarks/ac/analyze_formal.py` / `paper_stats.py`
