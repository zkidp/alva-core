# P2-03 frozen execution protocol

## Treatment and public-information parity

Both policies receive the current public request, the full prior public
evolution and requirement record, the current authoritative source tree, and
identical source-first tools. S0 is not memoryless. S1 alone receives four
optional, read-only queries over computed obligation lifecycle, evidence
disposition, and conventional source bindings.

The treatment is structured persistent obligation/evidence state—not access to
historical requirements. Neither policy receives hidden evaluator examples,
reference transitions, semantic/AIR identities, gold repair plans, or future
steps.

## Sessions and execution units

Every transition starts a fresh model session. Program state and public history
persist across a successful continuous chain; S1 ledger state also persists.
Opaque reasoning and tool transcripts do not persist across transitions.

The primary unit is project × policy continuous chain (four chains). A failed
independent verifier stops that chain; later slots are `NOT_RUN_CHAIN_STOP`, not
zero-valued failures. Outcomes are prefix length, first failure, and all-eight
success. The secondary denominator is 16 step-local transitions × two policies,
each starting from its frozen gold predecessor. Primary and secondary rows must
never be pooled.

## Provider and budget semantics

The frozen provider contract is Responses API, `gpt-5.6-luna`, reasoning high,
non-stored, foreground, non-streaming, no truncation, no parallel tool calls,
no automatic retry/replacement/reset, and completed-response-only canonical
Action Drain.

A provider request may begin only when prior reported cumulative tokens are
below 160,000 and the other request/wall limits allow it. This is an admission
threshold, not a realized billing cap. All actions returned by a completed,
authorized response remain subject to tool, wall, cancellation, allowlist,
argument, source-authority, safety, transaction, and verification gates.

## Request sealing

Templates are literal text plus named typed data sources, not fabricated future
request bytes. Once an authoritative state exists, the host deterministically
constructs the request, writes the exact bytes, writes and verifies its SHA-256
seal, and only then may transport admission succeed. Outcome-dependent chain
requests are never regenerated after their outcome is observed.

## Interpretation

This is developmental evidence. Four continuous chains cannot support a
population estimate or confirmatory p-value. Optional ledger availability with
zero adoption evaluates availability, not consumed-ledger information value.
