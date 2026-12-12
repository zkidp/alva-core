# append-family A/C Pilot 审计报告（v0.6.1）

状态：**pilot / 探索性审计**。覆盖两个 append 型任务（t05：durable PUT 增加
提交步骤；t06：recovery 增加损坏处理），每任务 A/C 各 3 次，共 12 次独立
真实模型运行。样本小、单模型，**不做 A/C 优劣结论**。

## 实验设置

- 任务：`benchmarks/ac/tasks/t05`、`t06`（冻结 fixture + TASK.md + hidden
  verifier，verifier 已加固：限定目标函数作用域 + 校验基准步骤完整）；
- 模型：`deepseek-v4-flash`（Codex CLI 0.147.0-alpha.1.2，provider=deepseek）；
- 每次运行：全新工作区 + 独立 Codex 会话（`codex exec --json --ephemeral`），
  token 来自 `turn.completed.usage`（真实用量）；
- 编译器：同一二进制（`alva/src/main.rs` 已含 AIR 检查 soundness 修复）；
- provenance：每个 `result.json` 记录 experiment commit、compiler/runner
  SHA-256、task/verifier hash、codex 版本与模型配置；
- 模式 C 工具层：`ac_client.py`（gateway）+ `aep.py` + `AEP_TOOLS.md`；
- hidden verifier 位于工作区之外，但**未做 OS 级隔离**。

## 结果

### t05（durable PUT 增加提交步骤）

| run | verifier | first_check | fix_rounds | tools | perr | wall(s) | in tokens | out tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A-00 | ✓ | ✓ | 0 | 8 | 0 | 33.8 | 97.0K | 1.5K |
| A-01 | ✓ | ✓ | 0 | 6 | 0 | 19.0 | 68.7K | 1.3K |
| A-02 | ✓ | ✓ | 0 | 7 | 0 | 35.0 | 97.4K | 1.6K |
| C-00 | ✓ | ✓ | 0 | 59 | 6 | 283.0 | 1.23M | 25.8K |
| C-01 | ✓ | ✓ | 0 | 106 | 13 | 471.1 | 5.68M | 36.8K |
| C-02 | ✓ | ✓ | 0 | 97 | 33 | 356.2 | 2.00M | 29.0K |

### t06（recovery 增加损坏处理）

| run | verifier | first_check | fix_rounds | tools | perr | wall(s) | in tokens | out tokens |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A-00 | ✓ | ✓ | 0 | 8 | 0 | 35.7 | 85.6K | 1.8K |
| A-01 | ✓ | ✓ | 0 | 7 | 0 | 35.4 | 83.3K | 1.4K |
| A-02 | ✓ | ✓ | 2 | 10 | 0 | 43.0 | 131.1K | 2.2K |
| C-00 | ✓ | ✓ | 0 | 53 | 11 | 182.9 | 0.92M | 15.7K |
| C-01 | ✓ | ✓ | 0 | 53 | 9 | 206.6 | 0.98M | 16.2K |
| C-02 | ✓ | ✓ | 0 | 138 | 15 | 804.3 | 5.02M | 73.5K |

中位数：A in ≈ 86–97K、wall ≈ 34–36s；C in ≈ 0.98–2.0M（约 **10–20 倍**）、
wall ≈ 207–356s（约 **6–10 倍**）。

### t01 高层工具验证（item 8 落地后，1 次真实模型运行）

| run | verifier | first_check | fix_rounds | tools | perr | wall(s) | in tokens |
|---|---|---:|---:|---:|---:|---:|---:|
| C-00 | ✓ | ✗（1 次修复） | 1 | 118 | 60 | 304.3 | 1.83M |

语义 diff 仅 `make_meta` / `bump_size`（两处 `Meta` 构造点）；isolation
audit 未发现越界访问尝试。这是 `check_transaction` 全量语义检查在真实
模型上的首次生效：模型第一次提交前被 `E_NAME_003`/缺失字段类错误拦下，
修复后通过。

## 数据支持的结论

1. **正确性（仅本样本）**：12/12 通过 hidden verifier；仅 t06 A-02 需要 2 轮
   修复（文本编辑路径），其余首次 check/commit 即成功。
2. **编辑局部性**：所有 run 的语义 diff（空白归一化）只包含目标函数
   （`put_object` / `recover`），无不相关实体变化。
3. **效率差异（实测，方差大）**：C 的 input token 约为 A 的 10–20 倍，
   wall-clock 约 6–10 倍，工具调用 8–14 倍。
4. **C 模式协议摩擦仍然显著**：6–33 次/run 的 `ok:false`，主要错误类型：
   `entity not found`（Agent 猜测/错误传递 entity id）、`unsupported
   position`（replace_expression 位置参数用错）、未知工具探测（`dump`、
   `list_steps`、`inspect_body`、`list_tools`）——Agent 反复试图查看 block
   内部结构，而当前 `inspect_function` 视图不含 body 细节，也没有对应的
   高层工具。这是 t06 C-02（138 次调用、5M token）高开销的直接原因。
5. **check_transaction 的局限（本次审计后已修复）**：本批 pilot 运行时
   `check_transaction` 只做结构性校验，类型/effect 错误要到 hidden verifier
   才暴露（对应路线图第 7 项）。该修复已在审计后落地：`check_transaction`
   与 `commit_transaction` 现在运行全量语义检查（`project::check_graph_
   semantic`），类型损坏程序在提交前即被拒绝，回归测试
   `tests/air/air_check_soundness_test.py` 已更新并通过。

不做「C 优于 A」或「A 优于 C」的结论。

## 审计说明（如实）

- 本次 re-run 在 `9c41a98` 之上的**工作树状态**执行（verifier 加固、守卫、
  provenance 等修改当时尚未提交）；每个 run 的 `verifier_hash` /
  `task_hash` / `runner_sha256` / `compiler_sha256` 钉住了实际使用的文件
  内容，`check_frozen` 对当前提交全部通过。正式实验（路线图第 10 项）将
  在干净提交上运行。
- 归档运行保留：`run-00-aborted-exploratory`（误中断）、
  `run-0X-compiler-v0`（AIR 检查修复前）、`run-0X-harness-v1`（PowerShell
  引号问题，C 3/3 失败）、`run-0X-pilot-v1`（本批之前的 t05 首次 pilot）。
- cargo 构建产物已清理（可再生），不提交。

## 下一步（路线图 7–10）

7. ~~commit 前全量语义检查~~ —— **已完成**（见上；conformance 全绿）；
8. 补齐高层工具：block/body 只读视图（解决 `dump`/`inspect_body` 探测）、
   record 字段、参数、effect 声明、控制流编辑（t01–t04/t07/t08 的 C 模式
   可行性）；
9. OS 级 Agent/verifier 隔离 + 工具 allowlist；
10. 随机交错的 8×2×5 正式实验。

## 隔离状态（item 9，如实）

已实现：runner 的 `isolation_audit`（transcript 命令级越界检测，记录到每个
result.json）+ prompt 显式隔离规则。t01 C 运行中 audit 未触发。

未实现：**OS 级读隔离**。当前环境非管理员，Windows Sandbox / 受限用户 /
ACL 拒绝读权限都需要提权；Codex CLI 的 sandbox 模式（read-only /
workspace-write）只限制写入与破坏性命令，不限制读。因此 Agent 进程技术上仍
可读取仓库内的 verifier（只能检测，不能阻止）。正式的 8×2×5 实验按路线图
保持在该项完成后进行。
