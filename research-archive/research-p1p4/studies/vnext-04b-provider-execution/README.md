# VNext-04B provider execution (additive)

Authorized after frozen commit `1d07389717866de89d584da28b882e8c5dec3125`.
No pilot, new population, scientific gate, core edit or freeze amendment.

The transport POSTs the original initial input file **bytes** to
`https://api.openai.com/v1/chat/completions`. Subsequent requests retain the
same parameters/tools, append actual assistant messages and tool outputs, and
apply the frozen remaining completion cap. No Chat-to-Responses conversion,
new instructions, model fallback, automatic retry, replacement or budget reset.
The frozen schedule runs sequentially, case concurrency 1.

The explicit credential file is read only inside the transport process; it is
not printed, copied or hashed into evidence. No model/metadata probe precedes
the scheduled first request. HTTP redirects are disabled. The socket timeout
is the episode's remaining wall time. Every attempt first writes an exclusive
pending marker and exact request bytes; then response bytes/hash, HTTP status,
response ID/model, usage and timing. A pending marker cannot be reused.

Transport failure terminates that episode without retry and the schedule
continues. Missing or inconsistent usage is null/unknown (never zero); known
subtotals are separately labelled. Actual assistant function calls are routed
through the frozen Episode. Argument shapes are checked without repairs;
denied/malformed attempts are metered too. No hidden evaluator is returned to
the model. A native commit terminates the episode, then the host evaluates the
final authoritative state. Noncommitted stops are evaluated as retained final
authority, not uncommitted private proposals.

Python/native harness exceptions stop the schedule with an incident record;
no completed episode is repeated. An interrupted process is not automatically
resumed or rerun. An additive repair requires a reproducible delivery defect,
preserved incident evidence and continuation over untouched schedule entries.

Raw/private inputs, attempts and workspaces remain outside Git. Only execution
code, pre-execution bindings, hash manifests and result summaries are public.
The paired analysis retains all 48 tasks and both directions. No p-values,
SESOI, significance/selection threshold or outcome-dependent exclusion.

Documentation consulted only for transport serialization/usage, not to change
the frozen model or protocol:
[official Chat Completions reference](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create).
OpenAI Docs guided transport schema checks; validate-data guides result QA.

```text
python -B -m unittest discover -s studies/vnext-04b-provider-execution -p test_run.py
python -B studies/vnext-04b-provider-execution/run.py --core CORE --private FROZEN_PRIVATE --output NEW_EXECUTION_TREE --key-file USER_DESIGNATED_KEY_FILE
```

The first command uses local fake responses only; it does not run a pilot or
send any request. The second runs the full frozen schedule, never a subset.
