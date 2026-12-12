# VNext-04E post-response action drain

## Result

The additive host policy passed all 12 deterministic acceptance tests and a
zero-provider replay of all 192 frozen 04B episodes.

| Replay class | Episodes | Result |
| --- | ---: | --- |
| Unaffected by action drain | 99 | Existing tool rows and terminal outcome exact |
| Received action newly drained | 93 | 93/93 direct actions executed successfully |

The 93 delivered actions were 44 inspections, 39 mutations, six checks and
four commits. All four commits succeeded and passed the unchanged joint
verifier. New replay terminals were 102 committed, 89 budget exhausted and one
incomplete response. The incomplete response remained undispatched.

## Implementation boundary

Request admission still uses the frozen Episode pre-request budget check. A
completed response is metered, then its returned-action batch is drained in
order without provider-request or token counters vetoing dispatch. Tool-call,
wall, cancellation, malformed/allowlist, conflict, authority, semantic and
transaction checks remain operative. Exhausted provider/token budget prevents
the next request.

This is deterministic implementation qualification, not prospective model
effectiveness evidence. No provider transport or model call occurred. Core,
04A recovery semantics, frozen 04B evidence, context handling, RecoveryContext,
batch patch and request-reservation semantics were not changed.
