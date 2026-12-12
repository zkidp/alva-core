# h09 MANIFEST — Error-handling evolution（1/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Error-handling evolution · 领域：request importer（3 层 call chain）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H02/H10）

- 核心义务：**error provenance** —— 3 层（parse → lookup → quote）错误身份
  必须穿过调用链保持，公共边界不得吞错/重分类；
- 与 H02（bool → result，**返回类型演化**）不同：本任务 **Result 已存在**，
  不改变任何返回类型，只改错误分类与传播语义；
- 与 H10（横向错误分流：recover vs propagate）不同：本任务是**纵向
  propagation distance**（provenance），不是选择性恢复；
- 无 schema 变化、无 persistence、无 state-machine；
- **CS-001/CS-002 声明**：H09 不是为复现 CS-001/CS-002 设计的；任务按业务
  error semantics 设计，后续 agent 执行中若出现 Result-propagation 或
  nested-control-flow friction，仅视为 emergent language evidence。

## Error Propagation Completeness（analysis metadata）

```text
parse provenance / lookup provenance / quote provenance /
payload preservation / success preservation / no accidental swallowing
```

## Anti-clone audit

- 无返回类型变化、无 schema/persistence/state-machine；
- 不提 `?` / try / unwrap / AEP operation；不针对已知 compiler bug；
- 无 grounding 陷阱：正常命名、单模块、无 ambiguous names。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  AA06E852DC60FA7116CB0F632AA426A50671221ACEEE45B1EED346894A885E60
base AIR export          DBBE17B463A6BEB0C41B7CFDFBF623FDB255319E237A792C0E1F95730707DFC6
base-src（author-only）  375C7D13343777CB9A8C840158E6F2612CFA14BB94A5CA7245DCB67A0594A412
solution/（oracle）      DF81771FB545FD33959D4AD8F0FBADA8558B6B56A40D7A63A4290BB674EC65BD
visible/h09_visible_test 34A1455443EB51B479AA51622728EE977C69C01BD03ABC4A7756DCB663555F6E
hidden/h09_verifier.py   72000C41C9EFE9290422D64C39C5666EA0A3170C140D3E5E8EA88004FF7A4353
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（3 条失败路径全部退化为 E_H09_FAILED）；
- solution → hidden verifier：**PASS**（provenance + payload + 无 generic）；
- visible：base PASS / solution PASS（success + parse_fail 有错误）；
- 确定性：`H09_SCENARIO` 显式驱动；无 wall-clock；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
