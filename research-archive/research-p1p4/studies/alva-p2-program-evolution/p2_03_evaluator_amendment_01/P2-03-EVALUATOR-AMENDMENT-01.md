# P2-03 Evaluator Amendment 01

The generic bounded host evaluator is now total over valid authoritative
workspaces. A task-produced missing required path is a structured ordinary
rule failure (`MISSING_REQUIRED_SOURCE_PATH`). Corrupt specifications, hash
mismatch, unavailable roots, path confinement violations, and verifier
execution failures remain fail-closed infrastructure incidents.

- Qualification: **PASS**
- Reference states: 16/16 PASS
- Targeted-wrong variants: 16/16 ordinary FAIL
- Malformed variants: 16/16 ordinary FAIL
- Introduction predecessors: 12/12 ordinary FAIL
- Slot 1 retrospective result: `ORDINARY_TASK_FAIL`
- Slot 1 rerun: NO
- Model calls during amendment: 0
- Evaluator specifications changed: 0
- Treatment inputs changed: 0
