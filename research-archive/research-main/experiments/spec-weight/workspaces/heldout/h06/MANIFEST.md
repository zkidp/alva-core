# h06 MANIFEST — State-machine invariant（2/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: State-machine invariant · 领域：approval workflow（单模块）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H05）

- 核心义务：**transition legality + state-associated-data consistency**：
  approve 清空 `decision_reason`、reject 必须非空并保存、reopen 清空、
  其他字段（note）跨 transition 保持；
- 与 H05（纯 transition-graph completeness，无伴随数据）**拓扑不同**：
  H06 的难点在"状态变化与伴随数据必须一致"；
- 与 M2（lease/expiry/attempt/restart + 时间语义）**完全不同**；
- `decision_reason` 在 base **已存在** → 无 schema evolution；
- 无 persistence / version / restart / migration。

## Transition + Invariant Completeness（analysis metadata）

```text
approve legality / reject legality (non-empty reason) / reopen legality /
decision_reason cleared on approve / cleared on reopen /
stale reason removed / other fields preserved /
Draft cannot approve/reject / Approved terminal-ish /
Rejected cannot reject again
```

## Anti-clone audit

- 无 lease/expiry/recover/attempt/restart/serialization/versioning；
- 与 RFC-0003 query replay、Record Update、A1 change-impact 无关；
- 无 grounding 陷阱：正常 entity/function 名、单模块、无 ambiguous names、
  task 措辞不映射任何 RFC-0005 operation 名。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  732A253E855DB3ADDD88782B16BE0D8629ACAD9B4D595CC0437FDA5158EA1A19
base AIR export          C392F4D046D2DBC7B5BDBE96010DDC5279284F09302B1E15BB5F0196F834744B
base-src（author-only）  CE1D2D10C3D2D2636AF93E42CC2BAA1943F487EFBF739EDB4DDD1BB14120170F
solution/（oracle）      D0C60339B2C0F4072228EA16A795FA30A0F47A8A166C621331EF85B743C0C4B5
visible/h06_visible_test 5841172A47F0996941E47938B0625B79BD7BE4FE76FD47DAA077AD93B9530EB5
hidden/h06_verifier.py   4B5241CB41361E43DFB72A34EEB9239AB7FC314740A74A321CC94154104FB6F4
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（5 项：stale reason 未清、空 reason 被接受、
  reopen 未清、Draft 可 approve、Approved 可 reopen）；
- solution → hidden verifier：**PASS**（9 场景全对）；
- visible：base PASS / solution PASS（只覆盖 submit->approve /
  submit->reject）；
- 确定性：`H06_SCENARIO` 显式驱动；无 wall-clock；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
