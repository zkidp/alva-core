# E3 evidence integrity report (frozen pipeline, 01)

Status: **PASS**

Evidence root: `e3-execution/out/` (96 formal runs only; defect-hold archive excluded).

## Checks

- 96/96 unique prespecified slots (24 tasks x 2 arms x 2 reps)
- all 6 per-run files present in every run dir
- termination = OK for all 96; attempt = 1; no reruns
- single binary SHA `512e4e13d3a0da90ad39cef8278009f6402d4faf45f453cab91c3fd772bf4fb3`
- single container digest across runs
- gate_env consistent with arm
- single response model `deepseek-v4-pro`, single system_fingerprint `a307abda487cd1b463329ccb945ce396`
- churn re-derivation from raw trajectory + final-state matches committed churn-derived.json: 96/96
- no crash fallback files in the formal evidence root
