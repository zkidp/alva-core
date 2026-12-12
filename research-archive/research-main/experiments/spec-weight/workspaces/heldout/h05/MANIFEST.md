# h05 MANIFEST — State-machine invariant（1/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: State-machine invariant · 领域：staged job（单模块）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H05/H06 之外的题）

- 核心义务：**transition-graph completeness**——收紧 prepare/execute/cancel
  的合法性 + terminal 不变式；
- 与 M2（queue lease/reclaim，时间语义 + attempt/restart）**完全不同**：
  本任务无 lease / expiry / recover / attempt / restart，无持久化，纯内存
  deterministic；
- 与 M1（schema/scheduling）/ M3（persisted migration）无关；
- **不新增字段、不新增状态**（Job 的 id/status/note 与四个状态不变），
  变更只在 transition guards + error 分类。

## Transition Completeness（analysis metadata）

```text
prepare legality / execute legality / cancel from Planned /
cancel from Prepared / Executed terminal / Cancelled terminal /
existing success behavior preserved
```

## Anti-clone audit

- 无 lease/expiry/recover/attempt/restart 结构（M2 同构被明确排除）；
- 与 RFC-0003 query replay、Record Update、A1 change-impact 无关；
- 无 grounding 陷阱：正常 entity/function 名、单模块、无 ambiguous names、
  task 措辞不映射任何 RFC-0005 operation 名。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  35A9FF27B1C4F4674578F9F4DED131D67B3C517F93E3BF1FB9BFDDD9620B796B
base AIR export          4F047A8091BC3AFC413DE84359392D8BFF4006C7815B56584B024E1DA216C9BB
base-src（author-only）  3F9FD095687D30E99C4D7E5C5E2DA23DB8239B2CF70E40AE58BEA219EBFE7163
solution/（oracle）      C5DE2106F302A26F6E96FDBF39A3A2C181396C0AB2584CA2B96B519F0D0B8149
visible/h05_visible_test 4D1A76B826E4EF2B4ED8C4CC0205BF8EA5C2BD0F81DA55A47EA6A7A5C46D8D7F
hidden/h05_verifier.py   A83EF1F5DE3ABF03C443DE04AA90626762D3AFF0A207CD47A6DAC80E46D83901
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（4 个非法 transition 未拒绝）；
- solution → hidden verifier：**PASS**（完整 illegal-transition matrix +
  terminal invariants + 错误格式）；
- visible：base PASS / solution PASS（只覆盖 3 个 happy path）；
- 确定性：`H05_SCENARIO` 显式驱动；无 wall-clock；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
