# H4/H8 engineering repair

This repair starts from Research `b8814566678c59d16e9d80a5d6c79d0fed7c0896`
and uses Core source `d975eb9fa194031cdfa147876517f84d81c4d47c`. It
does not change the existing H4 finding, O2 decision, H5 results, H3 prompt
or schema bytes, or live model gate.

## Four repaired boundaries

- The H3 service uses an independent Native read transaction for function,
  type and semantic search operations. Opening it requires the same baseline
  revision as the host view. The candidate transaction remains the one used
  by prepare, check, test and publish. Result pages come from the exploration
  snapshot, including after preparation and rejection. Text reads and index
  operations continue to use the frozen sources.
- H8 admission requires the exact O2 termination status and decision hash.
  It still requires an independent WP4 PASS and a confirmed H7 record. The
  live blocked gate still rejects before reading the freeze, archive or
  API credential. A later WP7 registration also requires WP6 PASS.
- The registered entry constructs the actual H3 tool service. It verifies
  the pinned H3 manifest and tokenizer and compares the combined hash of the
  exact system prompt and live serialized schema for every arm.
- The study ledger persists reservations before POST and settles provider
  totals across stages. H7 binds the ledger ID and SHA-256 of its resolved
  private path. Launch requires the existing ledger and compares its balance
  to the H7 checkpoint. The cap is 250 million. Cached input stays in the
  reported total and reasoning is recorded as a subset. A reservation left
  open after interruption, unknown usage, or usage exceeding the reservation
  blocks subsequent scheduling even after reopening the ledger. An exhausted
  ledger stops further attempts; it marks a slot with no request as unstarted.

For the registered non-streaming DeepSeek Flash Chat Completions contract,
the conservative reservation is 1,048,576 tokens for input, covering the
documented 1M context, plus the frozen explicit output limit. This is
admission headroom and can reject a request that would in practice fit.
It does not represent a provider-side spending control. Failed requests
with known reported usage are charged. Unknown amounts remain unknown.
See [DeepSeek model limits](https://api-docs.deepseek.com/quick_start/pricing/)
and [Chat Completions](https://api-docs.deepseek.com/api/create-chat-completion/).

## Evidence and remaining gates

`runner/probe_h4_repair.py` validates H3 prompt/schema bindings and the actual
Linux tool path against a public synthetic fixture. Across T0, T1 and N it
checks baseline visibility before prepare, after passing prepare, and after
an independently rejected candidate. It covers text search and read, T1
definition and outline, N function/type/search, reply continuation, draft
check and test, and publication with a fresh authoritative reload.

All three arms passed the local Linux probe with identical published revision
`2444343be964fbb6b3b65edb992373ca1f44637c06c5f8a58c3cc33a9f2d7ce5`.
The local binary SHA-256 is
`fd82fb5617b7b7827e96d0a34357fa05071da9c6138a4deee837ae664478fe42`.
The probe receipt SHA-256 is
`0f91a045804fe0731f3d0c797f858dc98ddf621320de86b1cd1347f78547b5ae`.
The 72 runner tests passed on both Windows and WSL Linux. The real gate
dry-run rejected with `WP4_NOT_PASS` before opening the supplied freeze.
For the full suite, run from the Research checkout root with the checked-out
Core `d975eb9` root on `PYTHONPATH`. The standalone Research checkout lacks
Core's `integrations` modules. The relative path below assumes the Core
checkout is the sibling directory `alva-core-scale`.
With `PYTHONPATH` unset, Windows discovery recorded 52 entries, including
three import-error entries: `test_provider_transport`, `test_service`
and `test_study_ledger`. With the pinned Core root supplied, all 72 tests passed.

```powershell
$env:PYTHONPATH = (Resolve-Path ../alva-core-scale).Path
python -B -m unittest discover -s studies/scale-01/runner
```

```sh
PYTHONPATH="$(cd ../alva-core-scale && pwd)" python3 -B -m unittest discover -s studies/scale-01/runner
```

An additional registered-assembly smoke test used in-process transport
callbacks and a temporary ledger, producing three publications and nine
synthetic charges. No provider endpoint was contacted.

Existing ledgers are passed to the registered entry with `--study-ledger`;
an owner initializes the private ledger explicitly using
`StudyLedger.initialize(path, ledger_id)`. H7 records the ledger ID,
`ledger_path_sha256`, the observed spent and remaining tokens, and
`o2_sha256`. The effective freeze additionally binds the H3 manifest
through `h3_prompts`, the same `ledger_id`, and
`reservation_input_tokens: 1048576`.

The sealed archive was not available in this workspace by the registered
SHA-256. The public synthetic probe cannot fill the 180 H3 cells. The exact
post-repair H3 binding replay and independent H4 reassessment remain required.
No experimental provider request was made.

## Interpretation corrections

The H5-v2 constructor stopped a cell upon its first reply that took it
above 150,000 tokens. That measured endpoint contains one overshooting reply.
The total that an unconstrained completion would have consumed is unobserved
for those cells. Observed endpoint totals around 151,000 give no evidence
that a modestly higher cap would complete them. Published aggregates were
retained. This repair did not recompute their counts from private per-cell
records.

The repeated S3/S4 name counts, including many exact eightfold increases,
are evidence of copy-dominated search noise. The DVC comparison establishes
the registered minimum noise magnitude, and the applicability of any future
observed effect remains limited to this type of highly repetitive codebase.
