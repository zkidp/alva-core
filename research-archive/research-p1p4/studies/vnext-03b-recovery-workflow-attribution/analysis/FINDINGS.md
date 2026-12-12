# Ordinary recovery needs continuation, not demonstrated context necessity

## Technical summary

All 54 OLD recoveries were reproduced byte-for-byte at their final state, with
identical final verifier objects. Every first recovery response was only
`inspect_project`: all 54 states compiled, none yet satisfied both intentions.
Continuing the recorded trajectories produced 54/54 final joint successes.
The strongest next variable is therefore **continuation after a read**, not
additional recovery context or more opportunities to retry rejected patches.

This does not establish that workflow alone caused the difference from original
SS3: its prompt, actors, history construction, identity and stopping rules also
differ. The original frozen study and VNext-03 remain unchanged. 02B's incremental
correctness benefit remains not demonstrated on this ceiling development set.

## The three recovery flows are materially different

Here original SS3 means the operative formal runner using the Repair-01
conversation wrapper and inherited `recover_group`, not a hypothetical native
runtime interaction. Entries describe executed code, not only protocol labels.

| Dimension | Original SS3 | VNext-03 OLD | VNext-03 NEW |
| --- | --- | --- | --- |
| Recovery actor | Stale/second writer, then first writer if compiler still fails | Stale writer only | Same as OLD |
| Public requirements | Both writer assignments, both normalized diffs, current compiler check | Own assignment in retained history; recovery asks to continue only it | Same facts plus own verbatim assignment in bounded context |
| History | Actor's initial history + combined recovery packet | Own initial history + short stale prompt + subsequent tool feedback | Same structure, different recovery instruction and context feedback |
| Interaction limit | One provider response per actor, at most two actors | Interactive conversation within inherited limits; one recovery cycle | Same as OLD |
| Model-visible tools | Inherited READ_TOOLS: inspect_project, apply_text_patch, check_project, finish | Same plus commit | OLD plus inspect_recovery_context and begin_recovery; advertised even initially |
| Budget behavior | 120,000 total / 32,768 output tokens and 1,200 seconds per conversation; recovery starts fresh counters | Recovery subtracts stale actor's initial total/output usage; wall timer restarts | Same as OLD; superseded attempts billed separately |
| Completion | After the actor's one response, compiler PASS returns RECOVERY_SUCCESS; joint verifier runs later | finish, no-tool response or exhaustion; then joint verifier | Same as OLD; begin does not certify intent |
| Session identity | Formal domain/seed + complete schedule row hash, including replicate; separate sort hash | Domain + candidate/interleaving/arm/role SHA256 prefix; new history/cache identity per arm | Same construction as OLD but NEW changes hash |
| Program/target identity | Tree-hash revision labels in combined diff packet | Separate core stale replay; Python source project used for agent edits | Core context/rebinding computed in side replay, then exposed through Python adapter |

Sources: `pilot-luna-v2/run_pilot.py` (`recover_group`, `run_conversation`,
`SessionRuntime`); `formal-luna-v2/repair-01/repair_runtime.py` and
`run_repair_resume.py`; both studies' `build_freeze.py`; VNext-03
`run_vnext03.py` and frozen tool/package definitions. Exact input hashes are in
`manifests/SOURCE-HASHES.json`.

The CONCURRENT label takes the same first/stale role order as W1_THEN_W2 in the
integration runner. These are recorded integration schedules, not measurements
of two live processes racing. Neither cross-study equivalence nor isolation of
all input histories should be inferred from matching schedule names.

## Most OLD recoveries are one edit, not repeated failed repair

The cohort is 54 group recoveries (18 tasks times three schedules). A patch count
is an accepted full-file replacement through the Python public tool path.

| Quantity | S06 (27) | S07 (27) | All (54) |
| --- | ---: | ---: | ---: |
| One accepted patch | 18 | 18 | 36 |
| Three accepted patches | 9 | 8 | 17 |
| Four accepted patches | 0 | 1 | 1 |
| Any rejected patch | 0 | 0 | 0 |
| First-response compiler PASS | 27 | 27 | 54 |
| First-response joint PASS | 0 | 0 | 0 |
| Final joint PASS | 27 | 27 | 54 |

Recovery took 4 responses in one group, 5 in 35, 7 in 17 and 8 in one. Both
intentions first passed at response 2 in 36 groups, response 3 in four, and
response 4 in fourteen. Finishing the protocol costs additional check/commit/
finish responses after the state first satisfies the evaluator.

For example, S06-C000 W1_THEN_W2 follows inspect -> logic patch -> check ->
commit -> finish. The reverse order follows inspect -> app patch -> logic patch
-> app patch -> check -> commit -> finish. These are saved successful sequences,
not newly optimized paths. All 54 are retained in `derived/ATTRIBUTION.json`,
including response-level predicates and compact action traces without patch
bodies. Multi-patch counts alone do not establish semantic trial-and-error;
there were no compiler-rejected attempts in these recoveries.

The one-response contrast is a **saved-trajectory truncation sensitivity**.
It must not be presented as an original-SS3 rerun or a randomized causal effect.
Nevertheless, a compiler-only stop after the initial read would terminate every
one of these observed OLD paths before restoring the missing intention.

## The extra tokens mostly occur during recovery, but are not all context text

Operative costs include both initial writer sessions and the final retained
recovery attempt per group. These are token counts, not dollar invoices.

| Phase/category | OLD requests | NEW requests | OLD total tokens | NEW total tokens | NEW minus OLD tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initial sessions, all actions | 752 | 741 | 1,283,291 | 1,288,181 | +4,890 |
| Recovery: context access / begin | 0 | 108 | 0 | 295,577 | +295,577 |
| Recovery: inspection / check | 107 | 106 | 252,999 | 412,835 | +159,836 |
| Recovery: patch | 91 | 94 | 269,815 | 421,034 | +151,219 |
| Recovery: commit / finish | 108 | 108 | 308,229 | 470,666 | +162,437 |
| Total | 1,058 | 1,157 | 2,114,334 | 2,888,293 | +773,959 |

The overall token difference is +36.61%; 769,069 of 773,959 extra tokens occur
in recovery. NEW emits 54 inspect-context and 54 begin-recovery calls.
Registration itself is host-side, with zero direct provider requests; its
compiler/runtime time was not isolated by these records. A response bucket
includes its full input history and generated output, not just the bytes of
the named tool or its result. Thus 295,577 is **not** the isolated causal cost
of RecoveryContext. Subsequent history growth, schemas and behavior can affect
every later bucket. Initial histories already differ, so even phase contrasts
are descriptive, not randomized within identical pre-recovery sessions.

All 2,388 actual raw response hashes were verified. All 108 operative group
usage objects reconcile exactly to 2,215 requests and 5,002,627 tokens. The
remaining 173 superseded requests account for 592,693 tokens, yielding actual
5,595,320 tokens. Nothing was removed from the incident expenditure account.

## What the evidence does not measure

`partial_application` in the frozen result is I1 XOR I2: name it
**one-sided intention satisfaction** in future derived reports. Storage-level
partial atomic write is **not measured by this endpoint**. Its zero value is
not a transaction-safety result.

Likewise, OLD's frozen `recovery_started = false` does not mean no recovery:
that flag is set by the NEW adapter's begin-recovery call. Both arms have 54
actual recovery conversations. Do not compare that flag as a shared event rate.

The model-facing commit tool returns a Python project hash; it is not a native
authoritative commit. Core stale/context reproduction is a separate host path,
and the model-facing begin-recovery adapter sets a flag after host-side core
begin has already run. For S06 rename, that side replay constructs the rename
from the public assignment. Consequently this study verifies the supplied
workflow/context delivery, not end-to-end native commit fidelity. The replay
here deliberately uses the *same* public tool implementation as the frozen
experiment; it does not upgrade its safety claims.

The final verifier's STRUCTURAL and BEHAVIORAL fields are both conjunctions of
its I1/I2 decisions plus a separate compiler check; this diagnostic does not
claim additional independent oracle implementations. Private recovery tool
outputs were not saved as a complete conversation ledger: OLD outputs here
are deterministic reconstructions, validated at the final state. NEW costs
and tool names come from raw responses, not a new reconstruction of core logs.
Existing append-only core logs may include diagnostic replays and are not used
to count operative invocations.

## Next step: isolate continuation, keep context optional

The zero-call diagnostic and prefix comparison are complete. A small live
contrast, if pursued, should use OLD only and change only one-response versus
interactive continuation, with identical starting state/history, prompt, tools,
token ceilings and evaluator. The concrete scope and remaining pre-call byte
bindings are in `protocol.md`; no live comparison was started or frozen here.

Do not add harder tasks, batch patch or new core implementation based on these
results. A later reminder-only arm can examine context necessity after a genuine
scenario requirement has been fixed; that is a different variable and wave.
The open question is not whether these saved paths need another response (they
do), but whether a useful ordinary recovery loop remains sufficient under
predefined realistic requirements. VNext-03 closed results and V2 formal
evidence remain intact; this report supplies narrower interpretation, not
replacement outcomes.
