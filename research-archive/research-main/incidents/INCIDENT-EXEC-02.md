# INCIDENT-EXEC-02 — Model API 402 (Insufficient Balance) recurrence during 64-run execution

> 状态：**CLOSED（2026-08-19）**。
> 原因：DeepSeek API 再次返回
> `402 Payment Required: Insufficient Balance`，模型调用路径不可用。
> 已按预注册 rerun policy 处理完成，不影响最终 64/64 VALID 结论。

## 时间线与影响

```text
r01–r53   VALID（真实 agent session；r24–r53 为余额恢复后的重跑/续跑）
r54       INVALID_HARNESS —— 真实工作 ~510.9s 后被 402 打断（t10 CONTROL rep1）
r55–r64   INVALID_HARNESS —— 纯 402 快速失败（~23s，仅隔离检查 + 402 错误）
```

受影响集合：**r54–r64（11 runs）**：t10×3（rep1 CONTROL / rep2 CONTROL /
rep2 TREATMENT）、t02×4（rep1/rep2 × CONTROL/TREATMENT）、t11×4
（rep1/rep2 × CONTROL/TREATMENT）。

## 关键细节：runner 自动标记为 VALID

这些 run 的 agent 进程以 exit=1 结束且 session.jsonl 存在，runner 的执行分支
按原逻辑将其记录为 `qualification_status: VALID`（与 INCIDENT-EXEC-01 首次
发生时一致）。因此 RUNLOG.json 一度显示 64/64 VALID；本次已机械重分类：

```text
session 日志：{"type":"error","message":"unexpected status 402 Payment Required:
  Insufficient Balance, url: https://api.deepseek.com/responses"}
```

判定：model invocation path corrupted（infrastructure），非 agent outcome。
按预注册 §7.1 处理：保留证据、记录 incident、标记 INVALID_HARNESS、
**same task × arm × rep 重跑**。

## 处理（已执行，零模型 token）

1. 11 个受影响 run 目录整体移入
   `/home/ubuntu/replay/confirmatory/execution_invalid_402b/`
   （保留 session.jsonl / meta.json / verify.log，生成
   `INVALID-RECORDS-402B.json` 索引）；
2. RUNLOG.json 与归档内 meta.json 机械重分类为 INVALID_HARNESS
   （附 invalid_reason / rerun_policy），其余字段不变；
3. 当前 RUNLOG：**53 VALID + 11 INVALID_HARNESS（r54–r64）**；
4. **恢复条件**：DeepSeek 账户再次充值后，重新
   `python3 confirmatory_host.py --phase execution --resume`，
   将自动跳过 53 条 VALID 并重跑 r54–r64。

## 实验影响

- r01–r53（53 条 VALID）保留，不重跑；
- r54–r64 重跑（同一 task×arm×rep），schedule/seed/顺序不变；
- 无 outcome-based 排除；无语义性修改；task/binary/docs/prompt/Δ_min
  全部未动。

## Resolution（2026-08-19，CLOSED）

```text
affected runs rerun under the frozen schedule (same task x arm x rep)
final execution: 64/64 VALID
no outcome-based exclusion
final evidence freeze: RUNLOG SHA 755532831F... (see
  research/CONFIRMATORY-01-EVIDENCE-FREEZE.json)
```

时间线保留原样；本记录仅作事故审计用途。
