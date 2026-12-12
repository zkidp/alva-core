# Reproducing the zero-model runner checks

Use the Core and runner revisions and the exact compiler/tokenizer hashes in
`RUNTIME-PINS-V1.json` and the final service summary. Public code, API shape,
prompts and reference bytes are versioned; the sealed tasks and raw execution
receipts stay in controlled storage. No command here calls a model endpoint.

Set `PYTHONPATH` to the pinned `alva-core` checkout so the `integrations` package
is importable. Use Python 3.11+ with `tokenizers==0.23.3`; the formal executor used
Python 3.10 with a TOML compatibility shim, recorded in the runtime inventory.
Install the frozen Rust SDK/registry and bubblewrap for the isolated Linux checks.

```sh
python -B -m unittest discover -s studies/scale-01/runner
python -B studies/scale-01/runner/count_interface.py \
  --tokenizer "$TOKENIZER" --output interface-new.json
python -B studies/scale-01/runner/probe_context.py \
  --project "$PUBLIC_S1" --alva "$ALVA" \
  --tokenizer "$TOKENIZER" --output context-new.json
```

Run each of `fault_probe.py`, `state_probe.py`, and `stale_revision_probe.py` with
the following flags on Linux. They use public S1 and synthetic helpers only.
The state probe includes six actual passing isolated evaluations; the stale
revision probe includes three, plus a separate trusted external AIR writer.

```sh
python -B studies/scale-01/runner/fault_probe.py \
  --project "$PUBLIC_S1" --alva "$ALVA" --toolchain "$TOOLCHAIN" \
  --registry "$REGISTRY" --tokenizer "$TOKENIZER" --output fault-new.json
```

The final 180 slots are the frozen draw's 3 pilot plus 12 formal tasks, four
scales and three arms. Resolve those 15 IDs mechanically from `TASK-DRAW.json`,
without a new draw. A custodian with the unchanged sealed archive can run:

```sh
python -B studies/scale-01/runner/run_service_witnesses.py \
  --archive "$SEALED_ZIP" --original-s1 "$ORIGINAL_S1" --corpus "$LAYOUT2" \
  --alva "$ALVA" --toolchain "$TOOLCHAIN" --registry "$REGISTRY" \
  --tokenizer "$TOKENIZER" --receipts "$PRIVATE_NEW_JSONL" \
  --tasks $REGISTERED_TASK_IDS
python -B studies/scale-01/runner/summarize_service.py \
  --receipts "$PRIVATE_NEW_JSONL" --compiler "$ALVA" \
  --draw studies/scale-01/TASK-DRAW.json \
  --runner-revision "$RUNNER_COMMIT" --core-revision "$CORE_COMMIT" \
  --output service-new-summary.json
```

The verifier requires 180 unique slots, real check/build/test success, bound
tested snapshots, matching published/freshly reopened revisions, and identical
three-arm model-visible modification feedback. It rejects partial matrices.
These witnesses validate modification and publication, not navigation optimality.

Source packaging used Windows `core.autocrlf=true`. The runtime inventory records
both deployed byte hashes and canonical LF Git-blob hashes. Python's universal
source newlines normalize the former; provider prompt files are LF, and shared
language bytes are explicitly normalized CRLF to LF. No raw receipt is normalized.

WP4 and WP5 are gates, not commands to bypass. The present batch stops at WP4's
external-noise failure; successful runner checks do not authorize a model call.
