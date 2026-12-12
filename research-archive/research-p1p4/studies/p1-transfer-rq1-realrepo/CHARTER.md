# ALVA-P1-TRANSFER Charter

Study: **Real-Repository Transfer of Interface Economy**

Research start: `2dffd2745bd9fe8017928028e13544b70c5b3325`

Branch: `codex/p1-transfer-realrepo-rq1`

Research question:

> Does a more compact but information-equivalent agent-facing observation representation reduce complete-task interaction cost on real Python repositories without materially degrading task correctness or safety?

This study is independent of the historical Paper 1 RQ1. Paper 1, ALVA Core, and RR/TOS evidence are read-only. The planned design requires 12 SWE-bench Verified tasks, two provider/model families, two observation arms, and two replicates (96 scientific sessions).

The provider rule was subsequently amended to bind DeepSeek `deepseek-flash` (resolved at setup to DeepSeek-V4.1-Flash) as Model B, superseding the original generic second-provider requirement. Authorized credentials became available and both provider tool-loop canaries passed. The mandatory preflight nevertheless did not clear because the only functional Docker evaluator backend has 112,073,789,440 free bytes, below the required 120 GB capacity, and no qualifying persistent mount is available. No scientific population, renderer treatment, schedule, smoke run, provider scientific generation, or evaluator run was created. Status is `TRANSFER_PREFLIGHT_HOLD` with blocker `TRANSFER_EVALUATOR_CAPACITY_UNAVAILABLE`.

The later Modal backend amendment supersedes that Docker capacity blocker without erasing the observation. The intended formal backend is now Modal for both agent execution and official SWE-bench evaluation. Modal authentication is not configured on the execution host, so the current terminal blocker is `TRANSFER_MODAL_CREDENTIAL_UNAVAILABLE`; scientific sessions remain zero.

The subsequent Linux/NAS amendment supersedes Modal while preserving that history. The fixed Linux host retains local Docker storage and uses LAN NAS for archives and non-Docker artifacts. Authenticated mounting and write validation passed. Twelve candidates completed 48 official qualification evaluations. Current status is DEVELOPMENT_IN_PROGRESS; scientific sessions remain zero. Earlier HOLD statements above describe prior checkpoints.
