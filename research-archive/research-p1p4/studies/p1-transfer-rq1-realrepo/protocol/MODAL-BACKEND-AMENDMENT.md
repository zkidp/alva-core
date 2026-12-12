# Modal backend amendment

This additive amendment supersedes the local/remote Docker capacity gate for future ALVA-P1-TRANSFER execution. It does not erase the prior observation that the inspected Docker host had only 112,073,789,440 free bytes and did not meet the 120 GB requirement.

## Backend

The intended common scientific backend is Modal cloud execution:

- mini-SWE-agent environment: `swerex_modal` / `SwerexModalEnvironment`;
- final evaluation: official SWE-bench harness with Modal;
- identical environment configuration for both arms and both model families;
- local and previously inspected remote Docker hosts limited to orchestration, Git, artifact assembly, and analysis.

The backend amendment occurred with zero formal tasks, zero formal schedules, and zero scientific sessions. It therefore changes infrastructure only, not the scientific treatment or population.

## Credential and canary gate

Modal authentication must exist before any cloud canary or population qualification. Secret values may not be printed, hashed, archived, or committed. Once authenticated, the non-scientific canary must validate `SwerexModalEnvironment`, an excluded official instance, command/read/edit persistence, patch extraction, official gold-patch evaluation through Modal, and local retrieval of logs/results. Canary instances are permanently excluded from formal membership.

## Continuous execution

After all Modal, qualification, renderer-equivalence, common-runner, smoke, safety, analysis, and schedule gates pass, one `FORMAL-FREEZE.json` must bind the 96-slot execution. Formal execution then runs continuously unless a predeclared hard stop occurs. Negative results, low correctness, model heterogeneity, repository difficulty, or lack of token savings are not stop reasons.

## Current result

At inspection on 2026-09-17, the Modal CLI was unavailable, no recognized Modal config file existed, and neither `MODAL_TOKEN_ID` nor `MODAL_TOKEN_SECRET` was bound in process, user, or machine environments. No secret was read or emitted. The Modal canary and all scientific execution remain unstarted. Current terminal blocker: `TRANSFER_MODAL_CREDENTIAL_UNAVAILABLE`.
