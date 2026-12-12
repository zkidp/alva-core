# CLOSE-01 harm-pair attribution

Read-only analysis of four frozen `BASELINE=FINAL_CORRECT`, `ALVA_CLOSURE=NOT FINAL_CORRECT` pairs. Categories are descriptive, not causal.

| Pair | Categories | Baseline / closure requests | Baseline / closure tokens | Observable boundary |
|---|---|---:|---:|---|
| CLOSE-13 | DISTRACTION, PREMATURE_CLOSURE_SIGNAL | 12 / 13 | 21120 / 23201 | ledger reached open_count=0 before a hidden-failing final state; treatment performed more distinct inspection/search activity before termination; treatment used more provider tokens, but did not stop on the token gate |
| CLOSE-17 | PREMATURE_CLOSURE_SIGNAL, STOP_BEHAVIOR_SHIFT | 14 / 10 | 21596 / 18079 | ledger reached open_count=0 before a hidden-failing final state; treatment stopped on an observed stale-revision tool result while baseline finished |
| CLOSE-21 | DELAYED_ACTION, DISTRACTION, STOP_BEHAVIOR_SHIFT | 14 / 9 | 21734 / 8912 | treatment made no accepted edit while paired baseline edited; treatment stopped on an observed stale-revision tool result while baseline finished; treatment performed more distinct inspection/search activity before termination |
| CLOSE-25 | DISTRACTION, PREMATURE_CLOSURE_SIGNAL | 11 / 15 | 18140 / 28035 | ledger reached open_count=0 before a hidden-failing final state; treatment performed more distinct inspection/search activity before termination; treatment used more provider tokens, but did not stop on the token gate |

The candidate bookkeeping-burden lesson is descriptively supported, but the traces do not establish that the ledger caused any failure. In particular, `CLOSE-21` produced no ledger events. The stronger design shift is therefore treated as a new action-space hypothesis: mechanically implied edits should be performed or constrained by the programming system, while underdetermined choices remain explicit typed holes.
