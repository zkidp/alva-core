# SS2 Reviewer Amendment 01

Status: `NARROW_REVISION_COMPLETE_PENDING_REVIEWER_RECHECK`

1. Repair-closure fidelity now uses a separate Mechanical Impact Oracle, while
   correctness uses a distinct Task Correctness Oracle. Generator inputs are
   deny-by-default and exclude both oracles, gold, reference, verifier, task
   hidden structure, outcomes, and seed. Every admitted task requires recall
   1.0, precision at least 0.75, no more than two false-positive sites, valid
   compiler evidence, and zero forbidden access.
2. `SS2-SESOI-UTILITY-JUSTIFICATION.md` independently grounds five points as
   roughly one additional success per twenty: large enough to justify the added
   compiler/governance surface, while ten points would exclude a still-useful
   moderate benefit.
3. Pilot/formal/reserve/retire membership and within-stratum order now freeze
   after treatment-blind qualification and before any pilot model call. Pilot
   outcomes can only continue the entire frozen design or terminate it. They
   cannot select or replace formal tasks.

The three-arm architecture, 96-task formal population, 864 formal sessions,
primary test, power simulation, and budget are unchanged. No model was called.
