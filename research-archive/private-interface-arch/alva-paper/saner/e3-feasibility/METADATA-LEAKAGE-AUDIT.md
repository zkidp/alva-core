# Metadata leakage audit (E3 formal runs)

Goal: the agent in the isolation container must NEVER see the candidate
metadata that would let it short-circuit the task (or leak the study).

## Agent-visible workspace (allowlist)

```text
alva.toml
src/**            (fixture source)
alva-air/**       (authoritative store, created by the run)
task statement    (injected as prompt text from the HOST; not a file)
```

## Forbidden in the agent-visible workspace

```text
candidate.json
checkspec / verifier specs
LOW canonical sequence / reference solution
wrong variants
hidden_verifier.py / qualify_candidate.py
QUALIFICATION-RECORD.jsonl / freeze manifests
```

## Mechanical no-leak gate (runs at rehearsal and at freeze)

```text
for each task x arm x rep slot, before model start:
  workspace file list == allowlist
  no file contains any of:
    "candidate.json", "wrong_variants", "low_sequence",
    "hidden_verifier", "migrate_signature solution", task solution text
  workspace hash recorded in the run provenance
```

Implementation: the formal runner copies ONLY `fixture/` and writes the task
statement into the prompt (never into the workspace); a pre-start script
verifies the allowlist and hashes the workspace. This audit is executed at
no-model rehearsal; the recorded workspace hashes are part of the frozen
analysis inputs.
