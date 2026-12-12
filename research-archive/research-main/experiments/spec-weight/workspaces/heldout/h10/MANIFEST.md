# h10 MANIFEST — Error-handling evolution（2/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Error-handling evolution · 领域：configuration resolver（≤2 层）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H09）

- 核心义务：**error policy（选择性恢复）** —— MISSING 才 recover，
  INVALID/INTERNAL 必须传播，不得吞错/掩盖；
- 与 H09（纵向 provenance / propagation distance）不同：本任务是**横向
  错误分流**（classify → recover | propagate），最多 2 层
  （resolve → public caller）；
- Result 已存在，返回类型不变（≠ H02 的 contract shape evolution）；
- 无 schema 变化（recovered marker 用确定性默认字符串本身，不加字段）、
  无 persistence、无 state-machine；
- **CS-001/CS-002 声明**：H10 不是为复现 CS-001/CS-002 设计的；后续 agent
  执行中的 Result/nested-flow friction 仅视为 emergent language evidence。

## Recovery Policy Completeness（analysis metadata）

```text
error classifier / recoverable branch / fatal branch A / fatal branch B /
success branch / fallback behavior
```

## Anti-clone audit

- 无返回类型变化、无 schema/persistence/state-machine；
- 不提 `?` / try / unwrap / AEP operation；不针对已知 compiler bug；
- 无 grounding 陷阱：正常命名、单模块、无 ambiguous names。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  3AACF2E2D418E4567D2D80A20B53C2535DDEA2F8C87AFD2AD857AB53F6C2C581
base AIR export          DD77FC56829FE76F52CF440CD3E06CBB4898B9C5482F87907EDF75919923E1F1
base-src（author-only）  BF2186A09C0B08A67E75401B479F76935890E8532D277C8EC3094DD5B5DF90A8
solution/（oracle）      810241F7291024CDECEAD0FE237E1AD3B930FB84F0E6BD2A77D159C0FA744380
visible/h10_visible_test C91EF7B3803ECAF246A77821F2BE72EC0EE23A16D32C90E944277233E4D80E70
hidden/h10_verifier.py   BBD5E65B9EE72235F202F37143EA919318FA782D59FA751DE3462D9356A749AF
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（INVALID/INTERNAL 被默认值掩盖）；
- solution → hidden verifier：**PASS**（4 场景全对）；
- visible：base PASS / solution PASS（success + missing recovery）；
- 确定性：`H10_SCENARIO` 显式驱动；无 wall-clock；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
