# h08 MANIFEST — Persistence/schema（2/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Persistence/schema · 领域：snapshot store（单模块，文件持久化）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H07）

- 核心义务：**persistence protocol evolution + derived integrity metadata**
  —— save 写入派生 checksum、load 校验、v1 无 checksum 兼容、upgrade-on-write、
  malformed 显式失败、业务模型与 projection 不变；
- 与 H07（业务语义变化影响 persistence）方向相反：本任务 **business model
  不变**，只变 persistence 协议；
- 与 M3（record field evolution + version + restart + next-save upgrade）
  拓扑不同：无新业务字段、无 version marker、无 restart/崩溃恢复、
  checksum 只存在于持久化格式；
- 无 lease/expiry/attempt/recover。

## Representation Completeness（analysis metadata）

```text
save format / derived checksum / load validation / old-format compatibility /
upgrade-on-write / malformed rejection / observable projection unchanged
```

## Anti-clone audit

- 无业务字段增删、无 version marker、无 restart、无 old-state migration；
- checksum 不是业务 schema field（应用可见状态不暴露它）；
- 与 RFC-0003 query replay、Record Update、A1 change-impact 无关；
- 无 grounding 陷阱：正常命名、单模块、无 ambiguous names、task 措辞不
  映射任何 RFC-0005 operation 名。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  819C3D2E19C61EEA7AB14D13E5CE45A7E64668D5614DA2D0BD302EE8CB1AEA0F
base AIR export          90F40903462E777FD6ABAE70597C6EB0972F7126446ADA5BFD6BCBC94838A857
base-src（author-only）  C4CA3A7D86EE0EBD65F2A09AD81FEB77CF945E76EAB3D9F3F270FE20B8C74092
solution/（oracle）      3869E92FB137342ADDB2104F2DB25C1620DE9F3E03EAA1AD0D8DE3E43645300C
visible/h08_visible_test 6D147C71F75E90830901425EB7A407F9B095789FDA2C0A5EDA9D60CDDF818CFA
hidden/h08_verifier.py   31FBC235085105C64E49DCAADFDD72D2638565338E8677D8F6D9A1AF694BBA78
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（upgrade 不写 checksum；checksum mismatch
  被忽略；duplicate payload 被接受）；
- solution → hidden verifier：**PASS**（7 项全对）；
- visible：base PASS / solution PASS（只覆盖 save + v1 load）；
- 确定性：文件种子显式 LF；`H08_SCENARIO` / `H08_ROOT` / `H08_PAYLOAD`
  显式驱动；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。

## 实验解释规则（preregistered）

若 ON trajectory：resolve/applicable/describe 顺 → 成功修改 save → commit
→ 最终只漏 checksum validation → hidden FAIL：记作
**Grounding succeeded; semantic completeness remained incomplete**（A1 证据），
AVCR 仍按 preregistration 记 0。
