# CONFIRMATORY-01 — No-Model Rehearsal Report

> 状态：**PASS（2026-08-18）· 零模型 token**。运行器：
> `capability-suite/confirmatory-01/harness/confirmatory_host.py`（v0.1，
> rehearsal 模式：gates → fresh workspace prep（air export）→ post-prep
> checks → teardown；无 docker run、无模型调用）。

## 结果（主 rehearsal，64/64）

```text
64/64 scheduled run IDs exact match（r01..r64，seed 20260818）
64/64 task / rep / arm / order exact match
schedule SHA = C415FEDDFED32FF93D30ABE4D32E263C6659B2C545ED0DDA07779EBE42CA33D7  PASS

CONTROL binary SHA PASS（B649C8FC...）
TREATMENT binary SHA PASS（23213D91...）

CONTROL docs：canonical chash PASS（E4F489C5...）· 37 tools
TREATMENT docs：canonical chash PASS（D1D91086...）· 41 tools
  shared RFC5 surface 37/37（lost = 0）· additions exactly 4
  （describe_construction / construct_expression / describe_capability /
   list_capabilities）

task asset hashes 16/16 PASS（task / base_src / base_air / solution /
  visible / hidden）
prompt identity PASS（F8BF0C9E...）
image digest PASS（0d391ed5...）
model/config/cap PASS（deepseek-v4-flash / relay / provider；A1 env absent）

fresh workspace 64/64（每 run 从 base-src 重新 air export）
no cross-run residue（teardown 后 0 workspace 目录）
no source / reference solution mounted（64/64 source_absent / solution_absent）
hidden verifier inaccessible to agent（64/64 verifier_absent）
output namespace unique（~/replay/confirmatory/rehearsal/<task>/<arm>/run-<rep>）
metadata path correct（每 run meta.json + SUMMARY.json）

model invocations = 0
token usage = 0
```

## Failure-path rehearsal（fail-closed，全部符合预期）

```text
wrong binary hash   → runner ABORT_BEFORE_EXECUTION（exit 3，prep 前）
wrong/missing docs  → runner ABORT_BEFORE_EXECUTION（exit 3，prep 前）
non-fresh workspace → runner ABORT_BEFORE_EXECUTION（exit 3，prep 前）
```

## Rehearsal 捕获并修复的 defect

```text
AP-02：16/16 base_air 冻结 hash 曾用 culture-aware 排序（'_' 在 '.' 前）
  计算，与 runner 的 canonical byte-order chash 不一致；base-air 文件内容
  两侧 byte-identical，仅记录 hash 错误。已用 canonical Python chash 重算
  并更新 SUITE-MANIFEST.json + 16 个 MANIFEST.md（incident 记录见
  CONTROL-PLANE-STACK-FREEZE.json incidents.AP-02）。

部署同步：服务器 t03/t04 TASK.md 曾为 authoring 早期措辞版（"Batch 2"），
  与冻结版（"Wave 2"）不一致；已重传，hash 核验通过。
```

两处均在任何模型 run 之前发现（model runs = 0），task 内容 / binary /
docs / schedule / Δ_min / protocol 假设均未改变。

## 结论

**NO-MODEL REHEARSAL = PASS → Protocol FROZEN → execution authorized
（等待显式 GO 后启动 run 1）。**
