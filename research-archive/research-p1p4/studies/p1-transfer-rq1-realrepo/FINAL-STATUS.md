# ALVA-P1-TRANSFER final status

## Final closure — 2026-09-17

Status: **CLOSED / 96_SCHEDULED_SLOTS_ACCOUNTED**.
Disposition: **TRANSFER_NOT_REPLICATED**.
95 terminal scientific sessions; one immutable pre-provider infrastructure
invalid slot (013); zero reruns/replacements. All 96 NAS archives validated
before unblinding; original response usage reconciled. Frozen and independent
post-closure validation PASS. 1,455 scientific provider requests, 1,897 actions.
Luna task-geometric token C/N = 0.985482 (12 tasks); DeepSeek = 1.033984
(11 complete tasks). Missing results are not imputed.

See REPORT.md and FINAL-VALIDATION.json for final evidence; the independent
arithmetic audit is postclosure/ARITHMETIC-VALIDATION.json. Paper 1 integration
recommendations are proposals only. Core, manuscript and historical evidence
remain unchanged. No follow-on experiment is started.

## Preserved monitoring checkpoint (superseded)

Current execution status: `REMOTE_HEALTH_UNOBSERVABLE_PENDING_RECONNECTION`.
The formal freeze was pushed at `8d4bc120e65081aef951261c85fe790c642afc0f`;
all frozen bytes matched the committed blobs and passed the Linux launch gate.
The first scientific request was recorded at Unix time 1789598316.5988042,
after the freeze commit at 1789598144 and successful push/receipt verification.
Last confirmed: 11/96 terminal, slot 012 active, no infrastructure-invalid
slots; the first 10 NAS archives were additionally reverified. Subsequent
execution state is UNKNOWN because SSH banner exchange is timing out.
The remote runner was not stopped or relaunched. No scientific effects were
read, no slots were replaced, and no frozen input was changed. See
`environment/EXECUTION-CONNECTIVITY-INCIDENT-01.json`. This is not a completed
study, a scientific outcome classification, or proof that remote execution stopped.

## Formal-start checkpoint

Current status: `FORMAL_FREEZE_READY_FOR_PUSH`. Twelve candidates qualified;
48/48 evaluations passed and all 384 qualification files were reverified.
Eight excluded-task smoke sessions completed, with 131 actual provider requests
and verified NAS archives. The final runner passed 16 synthetic unit tests and
a pinned-image, official-evaluator, NAS-archive zero-model end-to-end test.
The unique formal freeze binds all 96 slots before scientific execution.
Scientific sessions executed at this checkpoint: 0. The first scientific request
must be later than the pushed clean freeze commit and its execution receipt.

Current backend: fixed Linux Docker plus LAN NAS. Free local space observed at
the final development checkpoint: 103554146304 bytes; NAS: 7502540345344 bytes.
No current infrastructure blocker was observed. Core and Paper 1 are unchanged.
For phase-specific evidence precedence, see `README.md`.

## Preserved preflight history

Blocker: `TRANSFER_EVALUATOR_CAPACITY_UNAVAILABLE`

The original generic second-provider rule is superseded. Model B is DeepSeek `deepseek-flash`, resolved from current official documentation to DeepSeek-V4.1-Flash, with thinking enabled. After the credential was explicitly supplied, the non-scientific DeepSeek canary passed authentication, request acceptance, function calling, multi-turn tool-result continuation, JSON argument integrity, usage accounting, and exposed cache accounting. The OpenAI `gpt-5.6-luna` non-scientific tool-loop canary also passed. No substitute model or cross-provider credential reuse occurred.

The local host lacks Docker. The inspected remote Linux host has functional Docker on x86_64, but only 112,073,789,440 free bytes on its sole persistent root filesystem; no persistent mount reaches 120 GB. Docker reports only 2.805 GB reclaimable, which would remain insufficient, and no destructive cleanup was authorized or performed. These infrastructure observations are not scientific outcomes.

Scientific sessions: 0. Non-scientific provider calls: 7 (DeepSeek 5, including two development incidents; OpenAI 2). Input-token calls: 0. Formal tasks: 0. Valid sessions: 0. Infra-invalid scientific sessions: 0 because no scientific slot started.

Core modified: NO. Paper 1 modified: NO. Historical Paper 1 evidence modified: NO. RR/TOS evidence modified: NO.

## Modal backend amendment

The earlier Docker capacity HOLD remains part of the preflight history, but Modal cloud execution now supersedes local/remote Docker as the intended formal backend. The capacity observation therefore no longer blocks the amended design.

Current terminal blocker: `TRANSFER_MODAL_CREDENTIAL_UNAVAILABLE`.

No Modal CLI, recognized Modal config, `MODAL_TOKEN_ID`, or `MODAL_TOKEN_SECRET` is available on the execution host. Modal canary calls: 0. Scientific sessions: 0. Formal population: 0. Formal schedule: 0. Run `modal setup` on the execution host, then resume this branch.

Resume audit 01 rechecked the Windows orchestrator, three installed Windows Python runtimes, WSL Ubuntu, common isolated-tool locations, and the fixed Linux host. None exposed an installed/authenticated Modal client to this execution environment; the fixed Linux host's read-only authentication probe failed. The terminal blocker is unchanged.

Resume audit 02 found Modal CLI 1.5.5 at the Python 3.14 user-script location. `modal --version` passed, but both `modal token info` and `modal app list` exited 1 with the provider-classified condition `Token missing / Could not authenticate client`. No token material was read or recorded. The terminal blocker remains `TRANSFER_MODAL_CREDENTIAL_UNAVAILABLE`.

## Linux plus NAS amendment

The Linux/NAS amendment supersedes Modal. Authenticated SMB3 mounting of Public and write validation passed. Docker remains local at `/var/lib/docker`. Qualification completed at 2026-09-16T21:37:09Z with cache_level=base. Free local space observed after qualification was 111139160064 bytes; this is an endpoint observation, not a measured peak. Scientific sessions remain zero.

Current infrastructure blocker: none observed. Remaining preflight work: renderer equivalence, common runner, smoke, telemetry, analysis dry run, and formal freeze.
