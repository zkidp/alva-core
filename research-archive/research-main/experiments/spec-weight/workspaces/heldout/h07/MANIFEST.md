# h07 MANIFEST — Persistence/schema（1/2）

> Status: **AUTHORING_FROZEN（2026-08-13）**（self-test 通过后置位）。
> Shape: Persistence/schema · 领域：persisted task status（单模块，字符串
> encoding = persistence format）。

## Semantic shape fingerprint（为什么不是 M1/M2/M3，且 ≠ H08）

- 核心义务：**semantic variant completeness** —— 新增 enum variant 后，
  encoder / decoder / projection / round-trip / old-format compatibility /
  invalid rejection 全部覆盖；
- 与 M3（record field evolution：加字段 + 默认 + next-save upgrade）**拓扑
  不同**：本任务是 variant evolution，无 record field、无 version marker、
  无 restart、无 old-state migration、无 next-write upgrade；
- 与 H08（persistence protocol 变化，业务模型不变）方向相反：本任务业务
  语义变化（新 variant）影响 persistence；
- 无 lease/expiry/attempt/recover。

## Persistence Obligation Completeness（analysis metadata）

```text
variant declared / encode new variant / decode new variant / round-trip /
backward compatibility / invalid-data rejection / observable projection /
old behavior preserved
```

## Anti-clone audit

- 无 record field 增删、无 missing-field default、无 next-write upgrade；
- 与 RFC-0003 query replay、Record Update、A1 change-impact 无关；
- 无 grounding 陷阱：正常命名、单模块、无 ambiguous names、task 措辞不
  映射任何 RFC-0005 operation 名。

## 资产与冻结 hash（SHA-256）

```text
TASK.md                  F3C7886D97A356167F96D1FCDAC084AD7A8B060C53A1F8A7339D9665B98D8AD8
base AIR export          4C7D01C48A0BD374ECD7379999D711E7E0D887C2DF480B1616639A7EC6083ECC
base-src（author-only）  F421A57F67B8CB6B5C80FA652284C287AD961ED137E76516094A80253668171D
solution/（oracle）      D4C3FB469F870C70CEFDD4EF8C5D321D4C81EB254A44DAA2E6098B477635097B
visible/h07_visible_test 3CB10051F04B154EA5EAB9FEECCE93BAF19FE578FFBF46A84EB329A46845E775
hidden/h07_verifier.py   5F7A9E85236FE0DB83C02AEE679CD5F3767F3AB6D8B4A1271D0273F65C3CCE64
canonical AEP_TOOLS.off  docs/AEP_TOOLS.off.md（suite 级）
canonical AEP_TOOLS.on   docs/AEP_TOOLS.on.md（suite 级）
```

## Self-test 门槛

- `alva project check`（base + solution）：PASS；
- base → hidden verifier：**FAIL**（Skipped encode/decode/roundtrip 未实现；
  decode("S") 按 invalid 处理）；
- solution → hidden verifier：**PASS**（8 场景全对）；
- visible：base PASS / solution PASS（只覆盖 Pending/Completed roundtrip）；
- 确定性：`H07_SCENARIO` 显式驱动；无 wall-clock；
- OFF/ON workspace 语义一致；唯一差异 = canonical AEP 工具文档。
