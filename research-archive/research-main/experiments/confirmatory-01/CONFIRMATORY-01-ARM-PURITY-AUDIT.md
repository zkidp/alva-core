# CONFIRMATORY-01 — Arm Purity Audit

> 状态：**PASS（2026-08-18，机械证据）**。CONTROL（`v0.9-rfc0005-aep`，
> alva-core `97c88fd`）与 TREATMENT（`v0.14.1-rfc0008`，`f54155f`）之间的
> 差异必须严格等于 frozen intervention stack（RFC-0006/0007 + Layer A +
> RFC-0008）+ 直接需要的 plumbing；否则 confirmatory 因果解释不成立。

## 1. 方法

```text
git diff --name-only 97c88fd f54155f
git diff 97c88fd f54155f -- alva/src/（逐文件，检查 "-" 行是否触及既有行为）
```

## 2. 结果

### 2.1 Commit 列表（11 个，全部属 frozen stack）

```text
RFC-0006：a419080 / a30a32c / f494106
RFC-0007：f758728 / ae6fd79 / c2498fd
Layer A ：0162dcb
RFC-0008：6ae0b90 / 9fdbe14 / c80d8ad / f54155f
```

### 2.2 变更文件（alva/src）

| 文件 | 变更 | 分类 |
|---|---|---|
| alva/src/aep.rs | +62（RFC-0006/0008 ops 注册进 OperationSpec registry） | ALLOWED |
| alva/src/air.rs | +309（新增：NodeSpec、is_expr_kind pub 化、slot_allows_kind、create_nodes_atomic、canonical helpers、normalize_handle、resolve_canonical） | ALLOWED（唯一 "-" 行是 `fn is_expr_kind` → `pub fn is_expr_kind`，纯可见性） |
| alva/src/construction.rs | 新增（RFC-0006 ConstructionSpec registry） | ALLOWED |
| alva/src/capability.rs | 新增（RFC-0008 能力 catalog） | ALLOWED |
| alva/src/main.rs | +1934/−179（AEP handlers：新 ops + canonical/strict 接线；inspect_*/append_step/replace_expression handler 重构） | ALLOWED（"-" 行全部在 AEP handler 内，无 cmd_check/build/checker 路径改动） |

### 2.3 FORBIDDEN-CONFOUND 文件检查

```text
alva/src/ast.rs       （parser/language）   无改动
alva/src/check.rs     （type checker）      无改动
alva/src/codegen.rs   （codegen）           无改动
alva/src/s_expr.rs    （sexpr）             无改动
alva/src/diag.rs      （diagnostics）       无改动
alva/src/manifest.rs  （manifest）          无改动
alva/src/project.rs   （project）           无改动
```

结论：**语言语义、type checker、codegen、运行时行为、AIR semantics、
verifier 相关路径零改动**；唯一非行为改动是 `is_expr_kind` 可见性。

## 3. 分类总结

```text
ALLOWED
  RFC-0006 AEP construction surface（describe_construction / construct_expression）
  RFC-0007 operand handling（semantic handle / OPERAND_* / strict resolution）
  Layer A canonicalization（normalize_handle / resolve_canonical / KIND_MISMATCH）
  RFC-0008 capability discovery（describe_capability / list_capabilities）
  directly required docs/tests/plumbing（aep.rs registry、run_air_test.sh、
  tests/air/*、harness）

FORBIDDEN CONFOUND
  parser / language semantics        ：0
  type checker changes               ：0
  codegen fixes                      ：0
  runtime behavior                   ：0
  unrelated AIR semantics            ：0
  hidden verifier behavior           ：0
```

## 4. 判定

**PASS。** CONTROL ↔ TREATMENT 的差异 = frozen intervention stack + 必要
plumbing；可以继续使用 old-vs-new binary 设计，无需重构"同一 compiler
core、不同 control-plane surface"双 binary。

复核口径：本审计基于 `git diff` 的静态分类；确认实验 freeze 前可再对
`alva/src/ast.rs / check.rs / codegen.rs / s_expr.rs` 做一次
`git diff --exit-code` 复核（应返回空），作为 freeze manifest 中的机械 gate。

## 5. Final check（2026-08-18）— incident AP-01 修复后重跑 PASS

`CONFOUND-ARM-PURITY-DOCS.md`（AP-01）发现并修复 TREATMENT arm
agent-facing docs 缺陷（原引用 capability-catalog diagnostic delta 文档，
缺少 RFC-0005/base AEP 面）。修复后 Gate 1 重跑：

```text
BINARY PURITY
  parser/checker/codegen/runtime confound    NONE（ast/check/codegen/s_expr/
    diag/manifest/project diff 为空）
  AIR semantic confound                      NONE（air.rs 唯一 "-" 为
    is_expr_kind pub 化）
  allowed control-plane changes              PASS（aep/air/capability/
    construction/main + tests/plumbing）

AGENT-FACING PARITY
  CONTROL public tools                        37
  TREATMENT public tools                      41
  shared CONTROL/RFC5 surface                 37/37（lost = 0）
  TREATMENT additions                         exactly 4：
    describe_construction / construct_expression / describe_capability /
    list_capabilities

DOC ↔ REGISTRY（frozen binary f54155f aep.rs REGISTRY）
  registry_count                              41
  doc_count                                   41
  missing_in_doc                              0
  extra_in_doc                                0（非工具 token 与 CONTROL doc
    自身 token 模式一致：args/expected_positions/position/replace_expr/
    result/steps/text）

PROVENANCE
  binary SHA                                  PASS（23213D91...）
  commit                                      PASS（f54155f）
  docs hash                                   FROZEN（D1D91086...）
  old diagnostic doc                          87D0FD46... SUPERSEDED（AP-01）
  model runs before correction                0
```

**Gate 1：PASS（2026-08-18）。** 本审计与
`capability-suite/confirmatory-01/docs/AEP_TOOLS.on.md` 的冻结引用见
`CONTROL-PLANE-STACK-FREEZE.json`（`docs` / `docs_history` /
`incidents.AP-01`）。
