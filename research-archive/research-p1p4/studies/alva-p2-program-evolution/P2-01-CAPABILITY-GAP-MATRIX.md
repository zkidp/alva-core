# P2-01 Capability Gap Matrix

| Capability | Classification | Evidence |
|---|---|---|
| AIR transactional authoritative revisions | `CURRENTLY_SUPPORTED` | Canonical AIR store and revision checks exist. |
| Content-addressed node revisions | `CURRENTLY_SUPPORTED` | AIR nodes have canonical content hashes. |
| Named AIR entity handles across supported rename recovery | `CURRENTLY_SUPPORTED` | 02B recovery resolves current targets for bounded cases; not a general lifecycle ledger. |
| Compiler and executable project tests | `CURRENTLY_SUPPORTED` | All 16 references are qualified with the pinned binary. |
| Stable obligation IDs and lifecycle states | `SOURCE_BASELINE_CAN_SUPPORT` | This package implements them externally without changing source authority. |
| Explicit retirement/supersession records | `SOURCE_BASELINE_CAN_SUPPORT` | A ledger can record authority and retirement. |
| Revision-bound verification records | `SOURCE_BASELINE_CAN_SUPPORT` | Hashes and verifier identity suffice for this bounded workload. |
| Evidence invalidation on known file/symbol dependencies | `SOURCE_BASELINE_CAN_SUPPORT` | S1 can track dependencies using ordinary indexing. |
| Cross-revision entity mapping | `SOURCE_BASELINE_CAN_SUPPORT` | Ordinary symbol/refactoring indexes can cover these bounded patterns; equivalence remains empirical. |
| Persistent task requirement records | `SOURCE_BASELINE_CAN_SUPPORT` | No semantic authority change is required. |
| Bounded behavioral oracle | `HOST_ONLY` | Executable examples and host contract evaluator are outside AIR authority. |
| Obligation-to-verifier binding | `HOST_ONLY` | Current recovery obligations are bounded free-form strings, not kernel objects. |
| Lifecycle query and reporting | `HOST_ONLY` | The research ledger provides it; canonical ALVA does not. |
| Automatic evidence staleness from semantic dependency change | `MISSING_IN_ALVA` | Revision conflict exists, but obligation evidence invalidation is not a native general mechanism. |
| General obligation weakening authorization | `MISSING_IN_ALL` | Requires specification/governance not established here. |
| Natural-language intent formalization | `OUT_OF_SCOPE` | Unsupported requirements must remain UNKNOWN/host-reviewed. |
| General semantic merge or theorem proving | `OUT_OF_SCOPE` | Not required for P2-01 and explicitly excluded. |

## Decision-relevant answers

Current recovery obligations are bounded strings, not lifecycle objects. AIR revisions exist, but general obligation evidence invalidation does not. Stable handles cover bounded recovery cases, not universal identity survival. For this workload, S1 can represent the required IDs, retirement and revision evidence outside the language authority. No required capability has yet been shown to require ALVA-style authoritative state.
