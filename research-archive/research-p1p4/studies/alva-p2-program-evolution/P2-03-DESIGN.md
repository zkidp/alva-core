
# P2-03 S0 vs S1 design

Status: **FROZEN DESIGN ONLY**. Model execution is **NOT AUTHORIZED**.

P2-03 asks whether a persistent external obligation/evidence ledger improves
AI-agent performance on continuous software evolution while source remains
authoritative. It compares S0 Strong Source-First with S1 Source + External
Ledger. The only treatment difference is S1's read-only ledger query surface.

The primary outcome is continuous-chain prefix length, first failed transition,
and all-eight success for each project. A failure stops that chain. The secondary
step-local diagnostic starts each of 16 transitions from its gold predecessor
and uses a separate denominator.
