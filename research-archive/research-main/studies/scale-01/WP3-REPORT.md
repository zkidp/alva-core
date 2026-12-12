# WP3 当前验收记录

runner/plain_reply.py 提供三臂共用的纯文本代码回复与续读。模型工具消息的 content 是短头部和原文。统一上限为 12,000 UTF-8 字节，分页不切断 Unicode 字符。runner/text_sources.py 提供 T0/T1 共用的目录、保留原始换行的范围读取、正则搜索和有授权路径约束的精确替换。替换只返回内存草稿。

六个零模型单测通过，覆盖引号与换行、UTF-8 续读、全项目搜索及越界后快照保持。复跑 python -B -m unittest discover -s studies/scale-01/runner。

三臂调度器、T1 解析导航、N 回复接入、共用检查/测试/守卫/发布及 180 格预演未完成。正则搜索仍需接入可强制截止和清理的服务，再给模型使用。代码 token 读数、工具 schema 和提示词计数、故障注入、实际请求用量核算留待 runner 接入后测。

同函数样例 build.model.state_label 已通过实际 Native read_target 与共用文本读取器读取。三臂代码均为 45 token，含头部的回复为 T0 60、T1 60、N 54 token。S1 使用的 DeepSeek tokenizer 同上。样例只比较读取回复，尚无 T1 导航实现，不能作为 WP5 下界。见 runner/PLAIN-REPLY-SAMPLE.json。

## 2026-11-18 工程进展

T1 导航由编译器解析 AST 后生成定义、调用和类型使用位置，覆盖签名、契约、函数体、类型声明、外部函数声明、测试与 bench。公开多行 S1 包含 194 个定义，其中 148 个普通函数和 7 个类型。对这 155 个函数与类型逐一比较 T1 与 Native 视图中的相关函数集合，Windows、正式 Linux 执行器均无差异。结果见 runner/NAVIGATION-PARITY-WINDOWS.json 与 runner/NAVIGATION-PARITY-LINUX.json。类型签名的引用位置定位到所属声明的起始位置。

runner/shared_pipeline.py 将文本草稿解析成 AIR，转成声明或完整模块编辑，交给与 N 相同的 MaintenanceHost 检查、隔离构建测试、范围守卫及发布路径。文本草稿的 AIR 与暂存结果逐位比较后才进入验证。完整模块编辑仍保护模块元数据、已有测试和 bench。新增 extern 由可信组件策略的 allow_component_externs 显式开启，组件之外的模块头继续逐位受保护。

首次 S1 重放暴露了新增 extern 的接口缺口，早期回执作为 runner 故障记录保留。修复后重新运行所有见证。验证器注入入口同时支持生成的可执行 crate 与库 crate。N 的回复可继续使用共用纯文本代码分页。

最终在源码提交 d21c50362b27198dfa7f6c191a8713c01711a18e 上完成 18 个任务 × 三臂的 54 次 S1 见证。全部检查、隔离构建、行为测试及语料原有测试通过，全部发布后重新打开 AIR 核验成功，每个任务在三个臂发布的 AIR 修订一致。结果见 runner/S1-REPLAY-RESULTS.json，原始回执留在受控位置。本次验证覆盖修改与发布路径，读取导航另由上述公开语料检查核对。

同一最终编译器另完成 54 次原始资格复验，全部符合预期。runner/summarize_s1.py 验证两组矩阵各包含 54 个唯一槽位，并核对测试快照、修订、检查状态和三臂发布一致性。汇总见 runner/S1-QUALIFICATION-RESULTS.json，完整回执在 Linux 与本地受控位置均保留。

正则搜索已在可超时终止的独立进程中执行，返回后清理子进程。回归检查验证了灾难性回溯超时后仍可成功执行下一次搜索。研究 runner 的七个单测、Core 的 45 个 Rust 单测和 12 个范围守卫单测通过。

三臂调度器、统一模型工具服务、工具 schema 与提示词计数、故障注入、跨规模预演及请求用量核算仍待完成。本节属于零模型工程验证。

## 2026-11-22 四档见证完成

在布局 2 语料和同一个 d975eb9 编译器上，S1–S4 的 18 个任务、三臂确定性见证共 216 次，全部通过真实检查、隔离构建、测试、发布与重开核验。同一任务同一规模的三臂发布修订完全一致。抽取后对应的 180 个见证槽位全部通过。

S2–S4 的 162 个槽位见 runner/CROSS-SCALE-V2-RESULTS.json，S1 见 runner/S1-RECHECK-RESULTS.json。资格检查全部结束后执行了登记的哈希种子抽取，结果见 TASK-DRAW.json。

在四档分别针对原始 S1 的 155 个函数与类型定义，比较 T1 索引和 Native 返回的全项目相关函数集合，620 项查询全部一致，见 runner/NAVIGATION-V2-PARITY.json。四档 Linux 重生成的源码清单、TOML、语义模板与实例计划均和 Windows 产物一致。

当前完成的是确定性修改与发布见证，以及导航结果核对。三臂调度器、统一模型工具服务、schema 与提示词 token 核算、故障注入和实际请求用量核算仍待完成。
