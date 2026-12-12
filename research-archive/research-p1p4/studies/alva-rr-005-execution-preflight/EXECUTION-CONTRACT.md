# Prospective RR-01 Execution Contract

Status: frozen proposal; execution is not authorized by RR-00.5.

- Provider/API: OpenAI Responses
- Model: `gpt-5.6-luna`
- Reasoning: `high`
- Per-session generation requests: 24 maximum
- Model tool calls: 80 maximum
- Provider total tokens: 240,000 maximum; cached input remains included
- Maximum output reserve per request: 8,192
- Request bytes: 131,072 maximum
- Wall time: 1,800 seconds
- Request timeout: 180 seconds
- Concurrency: 1
- Fresh checkout and fresh provider session for every arm/task
- No retry, replacement, budget reset, rescue prompt, or trajectory transfer
- Raw requests/responses/tool records archived before derived results

`gpt-5.6-luna/high` is selected deliberately, not automatically: it preserves continuity with the prior recovery evidence while keeping this first 48-session mechanism probe bounded. The study tests outcome semantics, not model ranking; a model change would add a nuisance factor.

Each task is paired. Arm order alternates deterministically by the frozen population order: odd-index tasks run A0 then A1; even-index tasks run A1 then A0. No outcome can change the order. Both arms expose identical operation-call schemas and tools: revision, bounded read/search, the same recovery call, ordinary source edit, check, public test, and finish. The recovery request schema is identical; only the returned response conforms to A0 or A1.

Ordinary model/task failure is retained. A provider rejection or transport failure terminates that slot and is recorded, with no retry. A reproducible common implementation defect stops not-yet-started affected slots and creates an additive incident; completed slots are not overwritten. Unknown or incomplete provider responses dispatch no actions.
