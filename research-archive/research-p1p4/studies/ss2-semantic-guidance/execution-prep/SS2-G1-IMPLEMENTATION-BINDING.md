# SS2 G1 Substrate and Serializer Binding

Status: `FROZEN / PASS`

SS2 binds `zkidp/alva-core` branch `codex/core-substrate-v1` at commit
`c4bcfb8c092a2e54736b7d7955a63e5dc2d72566`. The exact Git archive SHA-256 is
`16c7f6b4561c66b6cd9eed0a2139198373d676f16d27f6b8610bf8e8e8915ebd`.
The release binary was built with `cargo build --release --locked` in
`rust:1.89-bullseye@sha256:8f72d971a31b278cebdb2eb64a44c3900ff27c716a4ef6f4db05946d10c9ae4e`.
Its SHA-256 is `d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad`
and `--version` is `alva 0.14.1-preview.2`.

The read-only binary is provisioned outside Git at
`/srv/alva/evidence/ss2-execution-prep/g1/bin/alva`.

The canonical diagnostic object conforms to the frozen
`SS2-DIAGNOSTIC-ATOM-SCHEMA.json`. PLAIN and STRUCTURED-EQUIVALENT are two
deterministic projections of that same object. REPAIR-CLOSURE contains the
structured diagnostic unchanged plus only the fields permitted by the frozen
repair-closure schema. The closure generator has a deny-by-default input
manifest and cannot mutate the program.

All three arms expose exactly the same agent-invoked transactional text patch,
transaction lifecycle, compiler check, task verifier, budget, and termination
contract. The harness contains no model client. Provider accounting requires
provider-reported input, output, and total tokens to reconcile and never adds
reasoning tokens to the total.

The G1 rehearsal uses twelve non-scientific diagnostic interface fixtures. It
contains no candidate statement, gold/reference answer, verifier, pilot or
formal outcome, schedule seed, or model output. Model calls are zero.
