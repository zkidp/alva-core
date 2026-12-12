# SS2 Task-Bank Specification

Create 144 fresh candidates, 18 in each of eight coordination strata:

| Stratum | Formal | Reserve | Pilot-only | Retire capacity |
|---|---:|---:|---:|---:|
| effect propagation | 12 | 3 | 2 | 1 |
| signature evolution | 12 | 3 | 2 | 1 |
| cross-module API update | 12 | 3 | 2 | 1 |
| contract propagation | 12 | 3 | 2 | 1 |
| rename plus dependent change | 12 | 3 | 2 | 1 |
| multi-site state invariant | 12 | 3 | 2 | 1 |
| caller/callee coordination | 12 | 3 | 2 | 1 |
| mixed coordination | 12 | 3 | 2 | 1 |
| **Total** | **96** | **24** | **16** | **8** |

Author A freezes arm-neutral statement and obligations. Author B, after the A
freeze, creates fixture, reference, Task Correctness Oracle, verifier, and
targeted wrong variants without evaluated-model assistance. A separately
generated Mechanical Impact Oracle contains only compiler/program-graph reachability
facts and cannot read the reference or correctness oracle. Reviewer C independently
checks determinacy, closure validity, serializer equivalence, substrate
equality, and floor/ceiling risk. Role identities and allowed-input manifests
must be frozen before candidate content.

After treatment-blind qualification, but before any pilot model call, freeze
all 144 candidate dispositions and the exact within-stratum order. Within each
stratum the first 12 qualified IDs are formal, the next three are reserves, the
next two are pilot-only, and the remaining candidate is retired. These
memberships and artifact bytes cannot change after pilot access. Pilot results
may only authorize the entire frozen design to continue or return
`SS2_DESIGN_REQUIRES_REVISION`; revision requires a fresh population.

E4/E5 and SS1 tasks are excluded. Tasks must require at least two coordinated
sites, must not expose the full answer in one diagnostic line, and must use no
network, clock, secret, or mutable external state.

Pilot tasks and sessions are excluded from confirmatory analysis and cannot
influence formal membership or reserve order.
