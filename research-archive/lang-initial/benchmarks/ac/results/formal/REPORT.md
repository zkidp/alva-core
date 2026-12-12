# alva A/C 正式隔离实验报告（8×2×5，Linux 容器隔离）

状态：**formal_isolated**。80 次独立隔离运行全部完成；single model（deepseek-v4-flash）、single host、每格 n=5，结论为初步
描述性统计，不做跨语言/跨模式普适性断言。

## 总览

- 总成功率：79/80（A 39/40，C 40/40）
- Fisher 精确检验（A vs C 成功率）：p=1.0000
- Mann-Whitney U（A vs C wall-clock）：p=0.0000
- Mann-Whitney U（A vs C input tokens）：p=0.0000
- 唯一失败：见下方逐任务表（t07/A/run-03，测试失败）

## 逐任务 × 模式（n=5/格）

| task | mode | pass | wall 中位(s) | wall 范围(s) | in tokens 中位 | first_check | fix 中位 | perr 中位 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| t01 | A | 5/5 | 57 | 40-66 | 156K | 4/5 | 0.0 | 0.0 |
| t01 | C | 5/5 | 357 | 286-462 | 2477K | 0/5 | 2.0 | 21.0 |
| t02 | A | 5/5 | 55 | 51-64 | 188K | 4/5 | 0.0 | 0.0 |
| t02 | C | 5/5 | 169 | 129-465 | 864K | 1/5 | 1.0 | 8.0 |
| t03 | A | 5/5 | 57 | 56-77 | 191K | 0/5 | 2.0 | 0.0 |
| t03 | C | 5/5 | 162 | 108-224 | 797K | 4/5 | 0.0 | 5.0 |
| t04 | A | 5/5 | 100 | 45-220 | 302K | 5/5 | 0.0 | 0.0 |
| t04 | C | 5/5 | 315 | 264-401 | 2005K | 5/5 | 0.0 | 17.0 |
| t05 | A | 5/5 | 54 | 46-120 | 148K | 5/5 | 0.0 | 0.0 |
| t05 | C | 5/5 | 324 | 181-389 | 2253K | 5/5 | 0.0 | 13.0 |
| t06 | A | 5/5 | 47 | 44-51 | 107K | 3/5 | 0.0 | 0.0 |
| t06 | C | 5/5 | 247 | 140-370 | 1342K | 5/5 | 0.0 | 8.0 |
| t07 | A | 4/5 | 98 | 64-121 | 397K | 4/5 | 1.0 | 0.0 |
| t07 | C | 5/5 | 833 | 474-1289 | 9693K | 0/5 | 2.0 | 30.0 |
| t08 | A | 5/5 | 67 | 57-76 | 230K | 4/5 | 0.0 | 0.0 |
| t08 | C | 5/5 | 220 | 162-557 | 1481K | 3/5 | 0.0 | 6.0 |

## A vs C 汇总

| 指标 | A | C |
|---|---:|---:|
| 成功率 | 39/40 | 40/40 |
| wall 中位(s) | 58 | 275 |
| wall 范围(s) | 40-220 | 108-1289 |
| input tokens 中位 | 190K | 1683K |
| first_check 通过 | 29/40 | 23/40 |
| fix 轮数中位 | 0.0 | 0.0 |
| 协议错误中位 | 0.0 | 11.0 |

## 失败明细

- **t07/A/run-03**：{"ok": false, "note": "build --test failed: RACE=1` environment variable to display a backtrace\n\n\nfailures:\n    test_meta_generation_roundtrip\n\ntest result: FAILED. 1 passed; 1 failed; 0 ignored

## 隔离与可审计性

- 每次运行：隔离自测 8/8 PASS（entrypoint 门控，失败即容器退出），无仓库挂载，relay-only 网络（仅 api.deepseek.com）；
- provenance 记录 image digest / network / model / compiler SHA-256 / prompt SHA-256；
- host_runner.py SHA 在 monitor 全程校验未变（db89c84a…），无中途修改；
- 运维事故（5/80 崩溃、重复启动）均已审计并归档，最终 80 次来自干净单实例运行。

## 已知 harness 异常（如实，影响解读）

- **C 模式 gateway 自动启动失败（40/40 C run）**：镜像中 `ac_client.py`
  缺执行位，entrypoint 直接调用报 Permission denied，`port.txt` 未生成。
  每个 C run 的 Agent 均自行诊断并手动启动 gateway
  （`python3 /opt/alva/ac_client.py serve ...`）后完成 AEP 编辑，40/40 仍
  通过 verifier。影响：C 模式结果有效（真实 AEP 编辑 + host 侧 verifier），
  但 40 个 C run 并非「harness 自动提供 gateway」的理想条件，而是「Agent
  自举 gateway」；A 模式不受影响。镜像已修复（chmod +x），供未来运行。
- **隔离自测**：entrypoint 门控（自测失败则容器退出非零）；全部 80 run
  docker_exit=0，抽查 session 前 8 行均为 8/8 PASS。

## 局限（如实）

- 单一模型（deepseek-v4-flash）、单一 1-vCPU 主机、每格 n=5；成功率差异（39/40 vs 40/40）样本量不足以支撑可靠结论；
- wall/token 的 C 模式显著更高（Mann-Whitney p<0.001），但这是工具协议开销 + 模型行为，非语言本身结论；
- 未做模型间/主机间/温度间的对照；t07 在 A/C 均为已知难点。
- C 模式结论叠加了「Agent 自举 gateway」的环境因素，不能直接外推为
  「AEP 工具层在无人工干预下的原生表现」。
