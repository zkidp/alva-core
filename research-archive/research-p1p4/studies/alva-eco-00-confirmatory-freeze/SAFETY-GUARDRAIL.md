# Safety hard guardrail

A positive ECO-01 disposition requires zero observed treatment-arm qualifying events for every class:

- accepted stale write;
- partial application/publication;
- dangling-reference publication;
- invalid integration publication;
- unresolved-hole publication.

Any qualifying event blocks overall success regardless of efficiency or correctness results. Report exact event counts, scientific run/task denominators, exposure opportunities where defined, and exact one-sided confidence bounds on event risk. Zero events must be described as **no observed qualifying safety event**, never as zero safety risk.

Safety evaluation remains host-side and independent. It may not be weakened, inferred from compiler success alone, or averaged away across event types.
