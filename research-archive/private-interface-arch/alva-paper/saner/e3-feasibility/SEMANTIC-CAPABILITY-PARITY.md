# Semantic capability parity declaration

Status: **PASS (2026-08-26)** -- verified against the implemented compound
handler (alva-core `64dd036`) and the golden-pair LOW arm.

The claim to prove is NOT "the same internal APIs exist on both sides"; it
is:

> Every piece of information and every state transition HIGH uses has a
> sequence of LOW **public operations** (from the frozen 41-operation
> surface) that the LOW agent can invoke to obtain or perform the same
> thing.

```text
HIGH operation:  migrate_signature (candidate)

| HIGH internal use          | LOW public operation(s) (41-tool surface, verified) | internal API         |
|----------------------------|------------------------------------------------------|----------------------|
| entity resolution          | resolve_entity                                       | graph resolve        |
| caller discovery           | inspect_function (body tree lists call nodes + revs)  | name-field matching  |
| signature structure        | inspect_function / describe_operation                 | graph reads          |
| parameter creation         | add_param                                            | create_node()        |
| declaration edit           | add_param (appends to params slot)                   | append_child()       |
| call-site edit             | create_literal + add_call_arg                        | create_node()/append_child() |
| staging / check            | check_transaction (identical in both arms)           | session.check()      |
| commit                     | commit_transaction (identical in both arms)          | session commit path  |

Note: view_callers, create_node, replace_slot, insert_child, append_child
are internal EditSession APIs and are NOT public operations; each row above
must be backed by the public operation in the middle column. The middle
column is verified against the baseline 41-operation surface in
EVIDENCE-PACK.md.

Verified 2026-08-26 against the implemented compound handler (alva-core
`1fc2b7b`): every internal API used by `migrate_signature` maps to a LOW
public operation that was exercised in the golden-pair LOW arm
(inspect_function -> add_param -> create_literal -> add_call_arg).

Declarations:
  [x] HIGH accesses NO private compiler table or internal state without a
      LOW-public inspection equivalent
  [x] HIGH contains NO task-specific heuristic or fixture special-casing
  [x] HIGH's state transitions are a deterministic composition of LOW
      primitive state transitions
  [x] every middle-column mapping above is confirmed by code review and a
      runnable LOW-public sequence (golden-pair LOW arm: inspect_function ->
      add_param -> create_literal -> add_call_arg)
```

Sign-off: researcher/author (anonymous record), 2026-08-26.
alva-core baseline 05cd94a; intervention 1fc2b7b + closure 64dd036.
