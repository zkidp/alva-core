# SCALE-01 H4 independent re-review

**Recommendation: WP4 may move to PASS.** All four repaired items pass. No finding blocks WP4. Seven non-blocking items are listed in §6. Items 1–4 there must be settled in the H8 freeze or before WP7 registration. Owner-authorized acceptance is recorded below.

**Scope and blinding.** Reviewed commit `b1bacec1e7b0f1830ad7ab94ee737f1b37727800` (branch `codex/scale-h4-h8-repair`, clean worktree, only an untracked `runner/__pycache__/`) against Core `d975eb9fa194031cdfa147876517f84d81c4d47c` (`alva-core-scale`, HEAD verified). Under `_private\` the reviewer opened only `scale-01\h4-review-20261130\H4-REVIEW-HANDOFF.md` and `H3-REPLAY-REVISION-COMPARISON.json`. The comparison JSON holds only task IDs, size, arm and revision hashes, with no task text. The reviewer did not open or unpack the WP2 delivery zip, any sealed task statement, task card, verifier, `tasks/`, `WP2-REVIEW-A.md` or `WP2-REPORT.md`. No file encountered looked like task content. The review made no model or API calls, used no SSH, and made no commits or edits to tracked files. Auditor scripts live outside the repository (scratchpad, paths in §5).

Reviewer: independent task-blind H4 session, 2026-12-01.

---

## 1. N-arm exploration pinned to baseline: **PASS**

**Code evidence**

- [runner/tool_service.py:157-168](runner/tool_service.py:157) `_explore_native` opens a **separate** `alva agent` process via `host._new_native()` with its own `begin_transaction`. It raises `EXPLORATION_BASE_MISMATCH` if that transaction's `project_revision` differs from `_baseline_revision`. The candidate stays in `host.tx` in a different process. Core [maintenance_host.py:192](../../../alva-core-scale/integrations/codex/maintenance_host.py:192) `_new_native` returns a fresh `CountedNative(self.factory(), self)`, and the `AepBridge` binds one transaction per process ([:75-79](../../../alva-core-scale/integrations/codex/maintenance_host.py:75)). Draft edits are staged inside the host's session and not written to disk before publish, so the reader process cannot see them.
- [tool_service.py:142-149](runner/tool_service.py:142) `_view` pins `_baseline_revision` on first use and raises `EXPLORATION_BASE_MISMATCH` on any later drift of the host view's base.
- [tool_service.py:224-238](runner/tool_service.py:224): `read_target`, `read_type` and `search_functions` all route through `_explore_native`. Prepare, check, test and publish still use the host's candidate transaction ([:239-253](runner/tool_service.py:239)). T0/T1 `read`/`search`/`definition`/`references`/`outline` read the frozen `TextSources` ([:199-223](runner/tool_service.py:199)).
- Operation names passed to the reader are hard-coded in `_perform`. Arguments are schema-validated with `additionalProperties: false`, so the model cannot inject `transaction_id` or choose a write operation on the unguarded reader.

**Commands run**

```text
# Windows, Python 3.14.0, PYTHONPATH=%USERPROFILE%/Desktop/alva-repos/alva-core-scale
python -B -m unittest discover -s studies/scale-01/runner
Ran 72 tests in 6.353s
OK
```

```text
# WSL Ubuntu-26.04, Python 3.14.4, compiler ~/alva-scale-wp3-target/debug/alva
# (sha256 fd82fb5617b7b7827e96d0a34357fa05071da9c6138a4deee837ae664478fe42 = the binary named in H4-H8-REPAIR.md)
PYTHONPATH=<core>:~/alva-scale-dev-packages python3 -B probe_h4_repair.py --alva ... \
  --toolchain ~/.rustup/toolchains/1.89.0-x86_64-unknown-linux-gnu --registry ~/.cargo/registry \
  --h3-prompts ../H3-PROMPTS.json --tokenizer .../output/scale-tokenizer.json --output $OUT
EXIT=0
T0/T1/N: baseline_phases 3, check PASS, test PASS,
published_revision 2444343be964fbb6b3b65edb992373ca1f44637c06c5f8a58c3cc33a9f2d7ce5 (all three)
binding_sha256 T0 a93f780f… T1 9bf8318f… N 7c9d5c4e… (= H3-PROMPTS.json arms)
receipt sha256 0f91a045804fe0731f3d0c797f858dc98ddf621320de86b1cd1347f78547b5ae  (byte-identical to the repair record)
```

**Auditor's own N write-then-read test** (`h4_auditor_probe.py`, real `alva agent`, real H3 `ToolService`). The shipped probe always explores before the first prepare, so the reader already exists when the draft is staged. This test also covers the reverse order:

| Phase | Result |
| --- | --- |
| A. `prepare_change` first, with no prior exploration (reader not yet created) | Host candidate tx contains `x + 99` (control: draft is real) |
| A. first-ever `read_target`/`read_type`/`search_functions` after the write | baseline only (`x + 1`, `original_field`, `base_only`, no `draft_only`) |
| B. after `check` + `test` on the passing draft, plus `continue_result` paging | baseline only |
| C. after a rejected candidate (`VALIDATION_FAILED`) | baseline only |
| D. forced host-view expiry → host reset and re-bootstrap | baseline only, `_baseline_revision` unchanged |
| E. publish passing candidate | `PUBLISHED`, `fresh_authority_matches: true`, revision `2444343b…` |

Fake-host unit test (`h4_mismatch_test.py`, 2/2 OK). If the reader's base differs from the pinned base, the call raises `AdapterHold` with cause `EXPLORATION_BASE_MISMATCH`, the reader is aborted and closed, and the service is terminal on the next call. Drift of the host view base during the slot also raises `EXPLORATION_BASE_MISMATCH`.

**Notes**

- The handoff is right that the H3 replay cannot prove this fix, since all arms publish identical revisions. This verdict rests on the code path, the shipped probe and the auditor probe above.
- **Test-suite gap (non-blocking).** None of the 72 unit tests exercises the H3 `tool_service.ToolService` exploration path. `test_exploration_is_pinned_after_prepare_and_validation_reset` ([test_service.py:168](runner/test_service.py:168)) imports `local_tool_service.ToolService` ([:10](runner/test_service.py:10)). The fix is currently covered only by the Linux probe. See §6.

## 2. O2/O3 gates: **PASS** (WP7 rule enforced in prose and by the manual WP6 gate only)

**Model admission accepts the exact O2 termination.** [run_registered.py:45-47](runner/run_registered.py:45) requires `WP5 == {"status":"TERMINATED_INSTRUMENT_UNUSABLE","decision":"O2-DECISIONS.json"}` and `sha256(O2-DECISIONS.json) == 47289558…`. The recomputed file hash matches. `MODEL-GATE.json` currently records exactly this WP5 value. WP4 PASS is required ([:43-44](runner/run_registered.py:43)). H7 must be PASS with a ledger id, integer `0 ≤ spent < CAP`, `remaining == CAP − spent`, the O2 hash and a 64-hex ledger-path hash ([:48-54](runner/run_registered.py:48)).

```text
python -B run_registered.py --freeze C:/nonexistent/freeze.json --freeze-sha256 00 --gates ../MODEL-GATE.json --dry-run
{"status": "REJECTED", "reason": "WP4_NOT_PASS"}   EXIT=2
```

Auditor gate matrix (`h4_gate_check.py`, `CURRENT_GATE` patched to a temp copy):

```text
o2_exact ACCEPTED
wp5_PASS_legacy REJECTED WP5_O2_TERMINATION_NOT_BOUND
wp5_extra_key REJECTED WP5_O2_TERMINATION_NOT_BOUND
wp4_BLOCKED REJECTED WP4_NOT_PASS
h7_spent_eq_cap REJECTED H7_NOT_CONFIRMED
h7_remaining_wrong REJECTED H7_NOT_CONFIRMED
h7_spent_bool REJECTED H7_NOT_CONFIRMED
h7_o2_wrong REJECTED H7_NOT_CONFIRMED
CAP 250000000
```

**WP7 rule.** [O3-PRE-PILOT-DECISION.md:11](O3-PRE-PILOT-DECISION.md:11) requires N strictly lower than **both** T0 and T1 at S4, with no fallback. [:22](O3-PRE-PILOT-DECISION.md:22) compares exact integers `tokens_N × correct_comparator < tokens_comparator × correct_N`. For positive counts this is equivalent to the ratio comparison, with no rounding. Zero correct N gives STOP. Zero correct in a comparator leaves WP7 ineligible. Unknown usage or an incomplete schedule gives no authorization. The rule is correct as written.

**Caveat (non-blocking for WP4/WP6).** The code enforces WP7 only as `gates.WP6.status == "PASS"` ([run_registered.py:79-80](runner/run_registered.py:79)). The O3 comparison is not computed anywhere in `runner/`, and `run_registered.py` binds no O3 hash. O3 itself defers this to H8 ([:30](O3-PRE-PILOT-DECISION.md:30)). Admission to WP7 therefore currently depends on whoever writes `WP6: PASS` applying O3 by hand.

## 3. Ledger: **PASS**

**Code evidence**

- [study_ledger.py:9-10](runner/study_ledger.py:9): `CAP = 250_000_000`, `FLASH_INPUT_BOUND = 1_048_576`.
- [run_registered.py:286-288](runner/run_registered.py:286): the registered path always passes `ledger=` and `reservation = 1_048_576 + max_tokens`, and requires `reservation_input_tokens == 1_048_576` in the freeze ([:118-119](runner/run_registered.py:118)).
- [local_scheduler.py:127](runner/local_scheduler.py:127): `ledger.reserve(...)` commits (SQLite `BEGIN IMMEDIATE`, `synchronous=FULL`) before `bounded_transport` is called at [:134](runner/local_scheduler.py:134). `HTTPTransport.__call__` ([provider_transport.py:29-35](runner/provider_transport.py:29)) is the only POST and is reachable only from there.
- [study_ledger.py:63-66](runner/study_ledger.py:63): any attempt not `settled` (`reserved`, `unknown`, `overrun`) raises `UNRESOLVED_PROVIDER_ATTEMPT`. This blocks every further reserve and the reopen in `execute_registered` ([run_registered.py:222](runner/run_registered.py:222)). Only one reservation can be outstanding at a time.
- [study_ledger.py:76-77](runner/study_ledger.py:76): `remaining < bound` raises `BudgetExhausted` and no POST occurs. Because settled totals never exceed their reservation, spent can never pass 250M unless an `overrun` occurs, and an overrun halts everything.
- [local_scheduler.py:135-142](runner/local_scheduler.py:135): failed requests are settled with known reported usage, or as unknown. An unknown or missing `total` makes the request `unknown`, raises `LedgerHold` and stops the run ([:216-219](runner/local_scheduler.py:216)).
- [run_registered.py:220-224](runner/run_registered.py:220): the ledger path hash and H7 id must match, and `available() > H7 remaining` is rejected as `STUDY_LEDGER_OLDER_THAN_H7`.

**Attempt to find a POST without a reservation.** `h4_ledger_attack.py` uses the real `Scheduler` and `StudyLedger` with injected transports. 10/10 OK:

| Case | Observed |
| --- | --- |
| Every POST (3 slots) | at POST time the newest row is `(1,081,344, 'reserved', NULL)` (1,048,576 + 32,768 test max_tokens); after: `available == CAP − 300` |
| Success response without `usage.total_tokens` | 1 POST, slot `UNKNOWN`, run stops; reopening the ledger raises `LedgerHold` |
| Transport hangs past active limit (unconfirmed timeout) | exactly 1 POST even after the worker finishes; row `unknown`; ledger held |
| Crash after reserve, before POST/settle | reopen raises `LedgerHold`; next run makes 0 POSTs |
| Remaining = reservation − 1 | 0 POSTs, slot `NOT_RUN`, run stops |
| Remaining = reservation exactly | 1 POST allowed, then `available == 0`, next slot `NOT_RUN` |
| Reported total > reservation | `overrun`, run stops, ledger held |
| HTTP 429 with reported usage 77 | charged (`available == CAP − 77`), run stops |
| `reservation=None` with ledger | `UNKNOWN_REQUEST_TOKEN_BOUND`, 0 POSTs |
| **`ledger=None`** | **3 POSTs, 0 ledger rows** |

The last row is the only unreserved path found. `Scheduler.run` defaults `ledger=None` and then skips reservation ([local_scheduler.py:87](runner/local_scheduler.py:87), [:127](runner/local_scheduler.py:127)). `execute_registered` never does this. No other module constructs `HTTPTransport` (grep: only [run_registered.py:233](runner/run_registered.py:233)). The path is therefore not reachable from the registered entry, but it is a defense-in-depth gap (§6).

Not independently verified: the provider's documented 1M context, which [H4-H8-REPAIR.md:33-34](H4-H8-REPAIR.md:33) cites as the basis for the bound. If it is wrong, the result is a single `overrun` that halts the ledger. At most one request's excess over its reservation can pass the cap.

## 4. Entry binding: **PASS** (code) — `REGISTERED-ENTRY.md` is stale

**Code evidence**

- Service: [run_registered.py:203](runner/run_registered.py:203) `from tool_service import ToolService`, constructed at [:271](runner/run_registered.py:271). The schema comes from `tool_service.schemas` ([:14](runner/run_registered.py:14)).
- H3 manifest: the frozen `h3_prompts` must be byte-equal to the in-repo `H3-PROMPTS.json` with sha `0e21bcc9…` ([:142-144](runner/run_registered.py:142), recomputed on the working tree and on the HEAD blob). Its `interface` must be `runner/tool_service.py:schemas` and its tokenizer hash must equal the frozen tokenizer ([:146-148](runner/run_registered.py:146)).
- Per arm, the frozen schema must equal live `schemas(arm)`, and `SHA256(prompt || NUL || compact live schema)` must equal the H3 `binding_sha256` ([:149-157](runner/run_registered.py:149)). The shipped probe independently reproduced the three H3 bindings against the live schemas and the pinned tokenizer (§1).
- `local_tool_service.py` is still imported, but only for `InfrastructureFault` and `canonical` ([provider_transport.py:10](runner/provider_transport.py:10), [local_scheduler.py:11](runner/local_scheduler.py:11)). Its `ToolService` and schemas are not used by the entry. It is covered by the `code_files` pin of all `runner/*.py` ([run_registered.py:100-102](runner/run_registered.py:100)).

**Auditor mutation test** (`h4_binding_mutation.py`, reusing the synthetic fixture from `test_run_registered.py`, 7/7 OK). The 72-test suite has no binding-rejection test:

```text
baseline fixture validates                         ok
one byte appended to N prompt      -> H3_LIVE_PROMPT_SCHEMA_MISMATCH:N
live schema description drift      -> RUNTIME_SCHEMA_FREEZE_MISMATCH
H3 interface = local_tool_service  -> H3_INTERFACE_OR_TOKENIZER_MISMATCH
substituted H3 manifest bytes      -> H3_MANIFEST_NOT_BOUND
tokenizer swapped                  -> H3_INTERFACE_OR_TOKENIZER_MISMATCH
reservation_input_tokens 1048575   -> CONSERVATIVE_INPUT_BOUND_NOT_BOUND
```

**H3 replay comparison** (recomputed from the 180 rows of `H3-REPLAY-REVISION-COMPARISON.json`): 180 unique task×size×arm cells, 15 tasks, 45 per size, 60 per arm. `repaired_H3 == H1` in 180/180 cells and `== original_H3` in 180/180. All 60 task×size groups have one revision across the three arms. `runner_commit` = the reviewed commit. The compiler `c0af9057…` equals the H3 Linux compiler named in WP4-AUDIT. The reviewer did not re-run the formal executor and relies on the executor's receipt for those 180 runs.

**Documentation defect (non-blocking).** [REGISTERED-ENTRY.md](runner/REGISTERED-ENTRY.md) contradicts the code:

- "Both WP4 and WP5 must explicitly be PASS" ([:19](runner/REGISTERED-ENTRY.md:19)).
- "WP4 STOP and WP5 NOT_RUN" ([:12-13](runner/REGISTERED-ENTRY.md:12)).
- The label list omits `h3_prompts` ([:33-34](runner/REGISTERED-ENTRY.md:33)).
- The `execute_registered` signature omits the ledger ([:62](runner/REGISTERED-ENTRY.md:62)).
- "29 tests" ([:83](runner/REGISTERED-ENTRY.md:83)).

Its header ([:3-5](runner/REGISTERED-ENTRY.md:3)) defers to `H4-H8-REPAIR.md`, which describes the binding correctly. The file does not itself state the H3 `tool_service.py` / `H3-PROMPTS.json` / schema binding.

## 5. Auditor artifacts (outside repo, not committed)

Auditor scratch files are retained in the local controlled workspace.

- `h4_auditor_probe.py`: N write-then-read on real `alva agent` (WSL).
- `h4_mismatch_test.py`: `EXPLORATION_BASE_MISMATCH` halts the slot.
- `h4_gate_check.py`: O2/H7 admission matrix.
- `h4_ledger_attack.py`: 10 ledger/POST cases.
- `h4_binding_mutation.py`: 7 binding rejection cases.

The scratchpad may be cleared. Copy the scripts if the owner wants them kept.

## 6. Non-blocking findings for H8 / WP7

1. **O3 not machine-bound.** Bind `O3-PRE-PILOT-DECISION.md` by hash in the H8 freeze. Before any WP7 registration, compute the O3 cross-multiplication from the WP6 receipts in code, rather than trusting a hand-written `WP6: PASS`.
2. **Line endings in hash bindings.** The replay comparison records `o3_sha256 = b6772548…`. The O3 file at `b1bacec1e` hashes to `6a0c0492…`. The reviewer confirmed that `b6772548…` is the CRLF rendering of the same blob (worktree `core.autocrlf=true`). The H8 freeze should state that all bound hashes are of git-blob (LF) bytes. Otherwise a Windows-made freeze will fail closed on Linux.
3. **`Scheduler.run(ledger=None)` posts unreserved.** It is unreachable from `run_registered.py`, but make the ledger and reservation mandatory in `Scheduler.run`, or assert both in `HTTPTransport`.
4. **Compiler/Core identity.** Nothing in code ties the frozen `binary`, Core `integrations.*` pins or runner bytes to the H3-replayed compiler `c0af9057…`, Core `d975eb9` and runner `b1bacec1e`. The H8 freeze reviewer must check this by hand.
5. **Missing unit tests.** The 72-test suite does not cover the H3 `tool_service.ToolService` exploration path (`test_service.py` targets `local_tool_service`) or the H3 binding rejections. Consider adding the §5 fake-host and mutation tests to the suite.
6. **Stale `REGISTERED-ENTRY.md`** (§4). Update it before H8.
7. **Cap overrun.** The cap can be exceeded by one request's excess over its 1,048,576 + max_tokens reservation before the ledger halts. This is acceptable and already documented. The provider's 1M context figure was not independently verified here.

## 7. Overall

The WP4-AUDIT blocker was that the H3-bound N arm read unpublished candidates. That blocker is closed in the bound service. The reviewer confirmed this on the real compiler, including the prepare-before-first-read ordering the shipped probe does not cover. The fix was followed by a 180/180 replay that matches H1 and the original H3. Under the H8 prerequisites from WP4-AUDIT §5:

- O2 admission is correct.
- The ledger reserves before every registered POST and halts on unknown or unsettled usage and at the 250M cap.
- The entry binds the H3 service, prompts, schema and tokenizer.

**Recommendation: WP4 may move to PASS. H7 then H8 may proceed, with §6 items 1–4 handled in the H8 freeze.** This describes the audit before owner sign-off.

## Owner-authorized sign-off, 2026-12-01 (Brisbane)

The study owner authorized acceptance in the handoff conversation. Codex records the owner's acceptance based on this task-blind assessment and the exact-compiler 180-cell replay. WP4 = PASS. The H8 findings remain prerequisites for model execution. The earlier WP4 audit remains the historical blocker record.
