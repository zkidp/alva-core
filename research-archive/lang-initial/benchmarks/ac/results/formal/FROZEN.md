# alva-v0.6.1-paper-artifact — 冻结清单

本文档 + git tag `alva-v0.6.1-paper-artifact` 冻结论文对应的一版系统与
全部实验证据。此后语言继续开发走新版本；引用本文实验时以此 tag 为准。

## 实验身份（80 次隔离运行，全部一致）

| 字段 | 值 |
|---|---|
| 模型 | deepseek-v4-flash（Codex CLI 0.146.1，provider=deepseek） |
| 主机 | ip-172-31-8-230（Ubuntu 24.04 AWS，1 vCPU / 454MB RAM） |
| Agent 镜像 | alva-ac-agent:local（digest `sha256:18d9bf96…`） |
| 网络 | alva-relay（iptables 仅放行 api.deepseek.com） |
| 编译器 | alva musl release，SHA-256 `60562adc…` |
| runner | host_runner.py，SHA-256 `db89c84a…`（全程未变） |
| prompts | 2 个（A 模式 / C 模式），prompt_sha256 记录于每个 run |
| 交错种子 | 20260807（确定性随机） |
| 运行 | 8 任务 × 2 模式 × 5 次 = 80 次独立隔离运行 |
| 结果 | 79/80 通过（A 39/40，C 40/40；唯一失败 t07/A/run-03） |

## 文件清单

- `REPORT.md` — 正式报告（统计 + 逐任务表 + 失败明细 + 已知 harness 异常）
- `raw-data.csv` — 80 次运行原始数据
- `formal-summary.json`（上级目录）— 完整结果（含 token usage / provenance）
- `../qualification/REPORT.md` — 资格验证记录（A 8/8、C 7/8；t07/C 未达标）
- `../pilot/REPORT.md` — 早期 pilot 记录（归档，非正式证据）
- 分析工具：`benchmarks/ac/analyze_formal.py`（统计 + 报告生成）
- 隔离环境：`benchmarks/ac/linux-isolation/`（Dockerfile、host_runner、
  host_monitor、isolation_self_test、host_launch/host_status/host_wait、
  cleanup-audit.log 约定）
- 任务集：`benchmarks/ac/tasks/t01..t08/`（fixture / TASK.md / hidden
  verifier / reference / frozen.json）

## 已知 harness 异常（影响解读，见 REPORT.md）

- 40/40 的 C 模式 run 中 entrypoint 的 gateway 自动启动失败
  （ac_client.py 缺执行位），Agent 自行用 `python3` 启动 gateway 后完成
  AEP 编辑；结果有效但叠加了「Agent 自举」环境因素。

## 复现路径（要点）

1. 主机：Docker 28.5、rust 1.97 + gcc（host 侧 verifier 需要）、
   codex CLI 0.146.1（`install_codex.sh`）；
2. 网络：`host_network.sh`（relay-only）；
3. 运行：`host_launch.sh`（单实例 formal + monitor）；
4. 等待：`host_wait.sh`；结果在 `/tmp/alva-iso-runs/formal-summary.json`。

## 冻结边界（不在此 tag 之后改动）

- 任务集内容（fixture/TASK/verifier）与 frozen.json 哈希；
- 实验相关脚本（host_runner/host_monitor 等）与已记录 SHA；
- 报告与原始数据文件。

语言功能开发（v0.7+）另起版本，不影响本 artifact 的可复现性。
