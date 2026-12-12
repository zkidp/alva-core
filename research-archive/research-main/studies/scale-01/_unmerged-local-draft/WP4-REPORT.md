# WP4 冻结前审计报告

2026-11-22。状态：**STOP；不得进入 WP5。** 正式审计详见 `PRE-FREEZE-AUDIT.md`。模型调用0，未改任务、协议、阈值或既有证据；审计者未直接提交，提交状态以协调者仓库记录为准。

| 通过标准/检查 | 实测或审阅结果 |
| --- | --- |
| 核对 WP0b–WP3 一致性 | 完成公开协议/计划/报告/runner/schema/任务盲 prompt 审阅；真实开源噪声条件不通过 |
| 列出臂间不对称及偏向 | 完成，包含节点片段搜索/正则、读取单位、索引/签名信息、提示/schema、原子编辑/文本 parse 与诊断缓解、短句柄及续读；另记录三臂共用测试支架约17个函数名称/签名依赖的验证契约风险，未独立复验，无直接臂偏向证据 |
| 记录语料与独立性限制 | 完成，保留合成结构、D1、D04 HTTP 顺序未核实及隐藏资格证据审计边界 |
| 授权范围与理想路径方法风险 | 已记录：公开15核心模块且核心四档相同，组件定向搜索/读取是合法候选，可能消除合成噪声造成的token增长；原有限集合提案尚不充分，不能从受限路径推断全局成本。未实测、未增门槛 |
| 最终服务 180 格 | source7f83cc543/service8ab6bed45版本pending，负责人报进度66/180通过，不充当最终验收；56/56与77/77中断批次独立保留、不合并分母；旧资格216/216不替代最终服务矩阵 |
| 公共故障/上下文/计量 | 最终FAULT V3 18/18；CONTEXT V2公共S1同函数正文严格相等、48代码token、回复66/66/62；INTERFACE V2 system+schema1121/1409/1345；Windows/Linux24tests按RUNTIME清单通过；真实供应商未测，旧版本证据保留 |
| 真实AIR stale-head | STALE-REVISION-PROBE-V1三臂3/3通过；source不变而external AIR变，publish明确拒绝、反馈相同、external head及磁盘不变，不能用TTL替代该证据 |
| 部署版本与环境 | RUNTIME-PINS-V1记录38文件deployed/canonical LF摘要及Git规范化匹配；CRLF部署差异披露，provider prompts LF/shared grammar normalize；Python/tokenizers/TOML shim/rustc/bwrap版本和摘要已记，审计未独立登录采集 |
| 模型可见授权输入 | 旧缺口已修，8ab6 READY三臂返回相同read_scope/write_modules；STATE-PROBE-V1公共S1同15模块，common已说明，待最终矩阵 |
| baseline/草稿状态一致性 | 旧探索baseline混用已修：独立CountedNative+pinnedfiles、每次prepare从authority、失败恢复原view/TTL、单次pub结束；STATE三臂通过、6次真实构建测试，待最终矩阵 |
| 外部噪声资格 | 固定 ripgrep 对照；155保守全集3行不足；私有必要子集检查的公开摘要18任务中1任务有实际目标不足，不能声称全部满足；完整卡关键词覆盖未声称 |
| 后续阶段 | WP5 未运行，WP6 未运行，不产生接口优劣结论 |

审计者保持任务盲，没有访问封存内容或私有原始回执。约17项指共用检验支架对模块级函数名称/签名的直接调用依赖，来自用户报告，本审计未独立复验；不是N读取附带的类型上下文。最终 WP3 矩阵到达后补充工程验收记录，并核对共享授权信息缺口的实际修复；本批 STOP 不因工程通过而撤销。
