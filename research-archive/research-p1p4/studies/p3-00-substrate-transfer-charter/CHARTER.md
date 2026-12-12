# P3-00 — ALVA substrate-transfer charter

## Decision

`TRANSFER_SUBSTRATE_BEFORE_LANGUAGE_REDESIGN`

The next research question is whether a narrow set of ALVA-derived transaction
and checking mechanisms helps agents evolve ordinary Python source while that
source remains authoritative. P3 does not treat the ALVA grammar, AIR, semantic
navigation, or external obligation representations as the intervention.

## Prior supported findings

The following bounded findings remain supported by their original frozen
developmental evidence:

1. Post-response action drain separated next-request admission from delivery of
   legal actions already returned by a completed response. In VNext-04F it
   eliminated provider/token-caused undispatched actions and increased joint
   correctness from 48/96 to 53/96 under the frozen developmental comparison.
2. Typed execution/recovery events and the existing transaction, stale-write,
   checking, and recovery boundaries remain useful shared infrastructure. They
   are observational or safety mechanisms unless an outcome study says more.
3. P2-03R demonstrated a valid source-action witness for all 16 frozen P2
   transitions. The P2-03/P2-03R evidence did not demonstrate an advantage for
   the external obligation ledger.
4. In CL-PILOT-02, Python passed all three W02 tasks while ALVA entered the edit
   loop on all three but did not achieve task correctness. This is a practical
   developmental result, not intrinsic language causality.
5. Immediate compiler-check delivery preserved repairable invalid intermediate
   source states but did not by itself close the late-action/construction gap in
   CL-MECH-02.
6. The compact static projection produced mixed discovery and replication
   signals. CL-MECH-04 found no uniformly separating navigation signature and
   substantial repeated projection cost.
7. CL-MECH-05 successfully delivered bounded on-demand navigation in one of
   three C1 tasks, but the strict net-economy condition held in 0/3 task pairs.

## Explicit non-claims

P3-00 does not claim that Python is superior, ALVA is inferior, language
familiarity is causal, a language redesign is unnecessary, transaction support
will improve model outcomes, or the earlier small developmental results are
confirmatory. It does not infer semantic correctness from compilation, a
successful operation from task correctness, recovery success from commit
success, or storage atomicity from intent-level outcomes.

## Closed tuning lines

- The W02-1/W02-2/W02-3 family is closed for mechanism tuning. It may remain
  historical evidence but cannot be used to tune P3 mechanisms.
- The CL-MECH-03 static projection is closed. It is neither modified nor reused.
- The CL-MECH-05 on-demand navigator is closed. It is neither tuned nor carried
  into P3-01.
- External ledger and RecoveryContext implementations remain experimental and
  are not promoted to defaults.

## P3 boundary

P3-01 holds Python source, public task information, model, budgets, acceptance,
and ordinary checks constant. S0 is a strong conventional source workflow. S1
adds only a transactional checked source-change substrate. The first P3 node is
zero-model design and feasibility; it does not run a pilot.
