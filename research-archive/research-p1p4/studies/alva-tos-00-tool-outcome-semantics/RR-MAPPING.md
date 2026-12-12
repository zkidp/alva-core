# RR mapping

| RR state | Ecosystem interpretation | Observed overlap |
|---|---|---|
| `APPLIED` | L2 state transition, sometimes accompanied by a diff/snippet | Common in structured editors |
| `ALREADY_SATISFIED` | unchanged state with request postcondition already true | Explicit in Aider; partly explicit for Goose write; not distinguished by the executed SWE-agent/Cline replace paths |
| `UNRESOLVED` | unchanged or changed state while request-derived postcondition remains false | Error/no-match is common, but generally not separated from already-satisfied without reinspection |
| `REJECTED` | operation refused before the requested transition | Common for no-match, multiple-match, and invalid patch cases |
| `INFRA_ERROR` | transport/runtime/adapter failure distinct from ordinary rejection | Protocols expose error channels, though granularity varies |

RR is best classified as **B: a finer classification of common designs**, with one comparatively uncommon result-contract distinction: an explicit split between already-satisfied and unresolved. It is not wholly novel and is not ALVA-only. The ecosystem usually exposes execution and local mutation outcomes, but revision binding and request-level completion are sparse.
