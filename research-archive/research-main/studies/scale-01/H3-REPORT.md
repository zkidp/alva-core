# H3 提示词与公开接口绑定交付

2026-11-29。本独立 H3/H5 会话未接触封存任务正文、任务卡、参考解、隐藏检验、
私有回执或以往实验任务与轨迹。未读取 WP2-REVIEW-A.md、WP2-REPORT.md 或 tasks/，
未打开、读取或解压封存 ZIP。实验模型 API 调用为零。

H1-REPORT.md 明确声明合并版本 `885b4b0bce9182e2ab8fdb895c0da617cd1b6c12`
完成 Linux 180/180 及两平台各 51 项 runner 单测后，本会话才开始编写和试跑。

## 已交付

- `runner/h3-prompts/common.txt`：三臂共用项目读取范围、守卫约束、检查与发布
  条件、分页说明和完整公共语言参考。没有可写路径或声明清单。
- `runner/h3-prompts/{T0,T1,N}.txt`：各臂工具调用说明，无臂间优劣比较或任务解法。
- `runner/h3-prompts/{T0,T1,N}-system.txt`：实际系统提示字节。
- `runner/h3-prompts/{T0,T1,N}-schema.json`：实际广告 schema 的紧凑 UTF-8 JSON。
- `H3-PROMPTS.json`：逐臂提示、schema、绑定哈希、字节/token 数和作者声明。
- `runner/build_h3_prompts.py`：仅依赖公共工具定义与语言文档的可复现生成器。

共用原句在三臂中完全相同：

> 除非任务要求，不要改变现有导出函数的名称与签名。

登记选定接口是 `runner/tool_service.py:schemas`，与 H1 的公开服务汇总及本次
Linux 合成试跑一致。旧 `runner/prompts/`、`tool_schema.py` 和
`run_registered.py` 属于另一套接口命名，本次保留原样；后续登记不得把旧入口
与本次新绑定混用。这一交付不声称旧模型入口已切换或获得运行授权。

## 精确计量

固定 tokenizer SHA-256：
`c90dfa01249db1be4245780a052ede752e1361c612ac6d08e2bdada7d599476b`。
使用 tokenizers 0.23.3，不加特殊 token。系统提示已包含一次公共语言参考，
不再重复加语言文档 token。工具 JSON 不排序、不转义非 ASCII，使用紧凑分隔符。

| 臂 | 系统字节 | 系统 token | schema 字节 | schema token | 合计 token |
| --- | ---: | ---: | ---: | ---: | ---: |
| T0 | 5,645 | 1,441 | 2,810 | 621 | 2,062 |
| T1 | 5,904 | 1,487 | 3,566 | 780 | 2,267 |
| N | 6,334 | 1,569 | 2,929 | 647 | 2,216 |

系统合成规则为 `common.txt` 字节 + 一个 LF + 对应臂 `.txt` 字节，不 trim。
绑定为 `SHA256(system || NUL || schema)`；所有单项完整 SHA-256 见 JSON。
语言参考规范化 CRLF 为 LF，其 SHA-256 为
`b5a4d55c994c8346c6cebdeb1f8266978417ca226caa2433ef6bddea1261cb4c`。

## 外部待办

前言作者的提示词与绑定交付完成。按此次委托，封存 180 格的新绑定由已有受控
执行者处理，本会话不执行或读取其原始回执。`H3-PROMPTS.json` 明确标为
`PENDING_EXTERNAL_CONTROLLED_EXECUTOR`；整个 H3 验收须等其公开复验报告后关闭。
H4、H6 和任何模型实验均未启动。
