# 8×2×1 Qualification Pilot 报告（Phase 1，Windows）

状态：**qualification pilot**。目的：在冻结正式实验面之前，用 8 个任务 ×
A/C 两模式 × 各 1 次真实模型运行暴露 runner / verifier / 协议问题。

## 结果

### A 模式：8/8 通过 hidden verifier

| task | verifier | first_check | fix_rounds | wall(s) | in tokens |
|---|---|---:|---:|---:|---:|
| t01 | ✓ | ✓ | 0 | 36.1 | 84.6K |
| t02 | ✓ | ✓ | 0 | 43.1 | 114.0K |
| t03 | ✓ | ✗ | 2 | 27.2 | 98.4K |
| t04 | ✓ | ✓ | 0 | 112.1 | 401.1K |
| t05 | ✓ | ✓ | 0 | 32.1 | 83.9K |
| t06 | ✓ | ✓ | 0 | 27.2 | 98.8K |
| t07 | ✓ | ✓ | 0 | 67.0 | 121.4K |
| t08 | ✓ | ✓ | 0 | 46.1 | 146.3K |

### C 模式：7/8 通过（t07 超时未完成）

| task | verifier | first_check | fix_rounds | wall(s) | in tokens | 备注 |
|---|---|---:|---:|---:|---:|---|
| t01 | ✓ | ✗ | 3 | 504.4 | 3.29M | 语义检查拦截 3 次 |
| t02 | ✓ | ✗ | 1 | 194.3 | 1.03M | |
| t03 | ✓（修复后） | ✗ | 1 | 56.3 | 317K | 初版 2 次失败，见修复 2 |
| t04 | ✓（修复后） | ✓ | 0 | 131.6 | 493K | 初版失败为 verifier bug，见修复 1 |
| t05 | ✓ | ✓ | 0 | 147.5 | 549K | |
| t06 | ✓ | ✓ | 0 | 186.6 | 831K | |
| t07 | ✗ 超时 | – | – | >1800 | – | 30 分钟未完成，见结论 |
| t08 | ✓ | ✓ | 0 | 112.3 | 572K | |

## 发现并修复的问题（Phase 1 目标）

1. **t04 verifier 路径假设 bug**：AIR 投影按模块名平铺（`calc.alva`），
   verifier 却按 fixture 的 `src/calc.alva` 找文件，导致 agent 正确的改名被判
   失败。修复：`verify_common.module_source()` 按 `(name "...")` 声明定位模块。
2. **set_effect 工具 bug（真实编译器缺陷）**：第一次 `set_field(pure=false)`
   改变了函数节点 revision，第二次 `set_field(eff=[io])` 用旧 revision 写到了
   不可达的旧节点，导致 `(eff io)` 从未真正持久化（两次真实运行都因此失败）。
   修复：每次 set_field 前重新解析实体。脚本测试确认 io/pure 往返正确。
3. **inspect 视图缺反馈**：`inspect_module`/`inspect_function` 不渲染 eff，
   `inspect_function` 没有 body 树，Agent 无法确认编辑结果，导致探测与误操作。
   修复：视图显示 `[pure]` / `[eff ...]`，`inspect_function` 与 `inspect_body`
   返回 eff/pure + 完整递归 body 树。

## t07/C 结论（未达标项）

t07（metadata schema 增加 generation 字段）在 C 模式下两次运行均失败：首次
1203s / 15.2M tokens 勉强通过，重跑 30 分钟超时。根因：
- 模型陷入「先改名 size→generation、再补 size」的策略，撞上内容寻址去重
  （同名同型 param 共享 revision，改名会同时影响两个节点）；
- 可行的简单路径（新增 generation 参数后，用 `replace_expression(position=
  right)` 把 JSON 的 size 段替换为 generation+size 组合 concat 链）未被模型
  在时限内发现。

结论：t07/C 当前不满足资格标准。正式 8×2×5 实验前需要二选一：
（a）给 C 模式补充「子表达式替换/组合」类工具或更明确的文档；或
（b）调整 t07 任务设计（如让 generation 可通过尾部追加实现）。其余 7 个
任务的 C 模式通过资格。

## 冻结状态（Phase 1 末尾）

- 任务面：`frozen.json`（8 套 fixture/TASK/verifier 哈希）已重新生成，
  `check_frozen` 全部通过；
- 每次运行的 provenance 记录：experiment commit、compiler/runner
  SHA-256、`prompt_sha256`、`tool_surface_sha256`（AEP_TOOLS.md +
  aep.py + ac_client.py）、task/verifier hash、codex 版本、模型配置；
- 编译器：`alva/src`（含本阶段 set_effect / 视图修复），conformance 全绿。

## 阶段 2 前置阻塞

本机无 Docker/WSL、非管理员——OS 级 Linux 隔离环境无法在本机建立。已准备
可部署的容器方案（`benchmarks/ac/linux-isolation/`），需一台 Linux/Docker
主机执行；在主机就绪前，8×2×5 正式实验保持冻结。
