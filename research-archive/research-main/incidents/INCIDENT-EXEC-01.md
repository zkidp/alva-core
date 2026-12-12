# INCIDENT-EXEC-01 — Model API 402 (Insufficient Balance) during 64-run execution

> 状态：**CLOSED（2026-08-19）**。原因：DeepSeek API 返回
> `402 Payment Required: Insufficient Balance`，模型调用路径不可用。
> 已按预注册 rerun policy 处理完成，不影响最终 64/64 VALID 结论。

## 时间线与影响

```text
r01–r23   VALID（真实 agent session，无 402）
r24       INVALID_HARNESS —— run 中途 402（588s 真实工作后被 402 打断）
r25–r61   INVALID_HARNESS —— 纯 402 快速失败（~23s，仅隔离检查 + 402 错误）
```

受影响集合：**r24–r61（38 runs）**。全部为 model invocation path
corrupted（infrastructure），非 agent outcome；已按预注册 §7.1 保留证据
（session.jsonl / meta.json / verify.log 原样）、记录 incident、标记
INVALID_HARNESS，并声明 **same task × arm × rep 重跑**。

## 判定依据

```text
session 日志：{"type":"error","message":"unexpected status 402 Payment Required:
  Insufficient Balance, url: https://api.deepseek.com/responses"}
```

该错误与 agent 行为无关，属于 provider 账户余额耗尽的外部基础设施事件；
不是 harness 代码/配置缺陷（harness 本身工作正常，23 条 VALID 可证明）。

## 处理

1. 执行已暂停（runner 停止，后续 402-failing run 不再累积）；
2. RUNLOG + 受影响 run 的 meta.json 已机械重分类为 INVALID_HARNESS
   （附 invalid_reason / rerun_policy），其余字段不变；
3. runner `--resume` 已更新：跳过 VALID，自动重跑 INVALID_HARNESS +
   未运行 run（同一 task×arm×rep）；
4. **恢复条件**：DeepSeek 账户充值/恢复后，重新 `--phase execution --resume`，
   从 r24 顺序重跑至 r64。

## 实验影响

- r01–r23（23 条 VALID）保留，不重跑；
- r24–r61 重跑、r62–r64 继续，schedule/seed/顺序不变；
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
