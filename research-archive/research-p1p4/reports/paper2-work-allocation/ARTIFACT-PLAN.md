# Open-science and artifact plan

| Class | Content | Planned handling |
|---|---|---|
| Safe for anonymous release | Analysis scripts, classifier spec/code, processed aggregate tables, closure definitions, figure data | Copy into sanitized anonymous package |
| Requires anonymization | Generator V2, task manifests, live adapter, schedules, validation and hash manifests, reproduction instructions | Remove repository owner, paths, commit links, metadata, and identifying comments |
| Private/raw evidence | Provider request/response bytes, complete trajectories, private acceptance/reference trees | Release only if licenses, provider terms, privacy, and answer-leakage review permit; otherwise controlled hash-bound archive |
| Cannot release during review | Credentials, provider identifiers, private repository history, local machine details | Exclude completely |

Future anonymous package, where feasible:

1. Generator and frozen configuration.
2. Sanitized task/public-verifier manifests.
3. Live adapter and conformance tests.
4. Mechanical-request classifier and deterministic analysis scripts.
5. Non-sensitive processed EFF-01 results and figure/table data.
6. Hash manifests binding withheld raw evidence.
7. Environment lock and reproduction instructions.

Before release: independent anonymity scan, license/provider-terms review, clean-room unpack/reproduction test, and explicit disclosure of withheld evidence. P0 does not publish or upload anything.
