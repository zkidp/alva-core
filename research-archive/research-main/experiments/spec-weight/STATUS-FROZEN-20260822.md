# SPEC-WEIGHT — Frozen status record (2026-08-22)

> Operational status snapshot confirmed by the author on 2026-08-22.
> This record does not modify the protocol and adds no rules.

```text
PHASE 0/1               PASS
PHASE 1.5               PASS

OLD SESSION B           QUARANTINED / NON-PROTOCOL
                        (tmp/quarantine/session-b-nonprotocol, on disk)
REPOSITORY               CLEAN
BLIND BUNDLE             FROZEN
BLIND BUNDLE SHA-256     1268A47B42759F67E78179B50455F5273A5EC2A22E214CD173EE8FEBE8242A1D
UNBLIND KEY              SEALED
SESSION A OUTPUT         EMPTY (tmp/session-a-output)
SESSION B OUTPUT         EMPTY (tmp/session-b-output)

UNBLIND                  FORBIDDEN (until A and B frozen)
COMPILER CHANGE          FORBIDDEN
DECISION.md              FORBIDDEN (Session C only)
SPEC-DISCHARGE           FORBIDDEN
```

## Next: two clean sessions (fresh chats, user-run)

Session A (blind coding) receives only the blind bundle
(`tmp/spec-weight-blind-20260822/`: MIGRATION-CODING-PROTOCOL.md,
BLIND-MANIFEST.json, BLINDED-CASES/). Prompt: `tmp/session-a-prompt.txt`.

Session B (SPEC-WEIGHT-00 audit) receives the frozen protocol/base artifacts
per `tmp/session-b-prompt.txt`. Outputs must NOT include DECISION.md and must
NOT consume Session A results.

## Acceptance criteria (recorded from author, 2026-08-22)

Session A frozen artifacts only:
`BLIND-CODING.json` / `BLIND-CODING.csv` / `CODER-NOTES.md` /
`CODING-FREEZE.json`; 136/136 cases; frozen G1–G9/G6a–d rubric; no new
taxonomy; INSUFFICIENT_EVIDENCE permitted; no stage/RFC/run leakage; no
chronology inference; no unblinded stage comparisons.

Session B frozen artifacts only:
`ADDRESSABILITY.json` / `CONTRACT-DENSITY.json` / `AUTHORING-CEILING.json` /
`ADDRESSABILITY-REPORT.md` / `GATE-FACTS.json` / `AUDIT-FREEZE.json`;
immutable-base traceability; pre-existing contracts only; separate
HISTORICAL_CORPUS / AUTHORING_POOL denominators; host-only/not-computed
preserved; strict independence; Gate 1–4 thresholds unchanged; no DECISION.md;
no Session A results.

## Session C (after both frozen)

```text
1. verify A freeze
2. verify B freeze
3. open UNBLIND-KEY (sealed copy: server /home/ubuntu/replay/spec-weight-sealed,
   local tmp/spec-weight-sealed)
```

C1 migration reconstruction -> DESCRIPTIVELY_SUPPORTED / INCONCLUSIVE /
NOT_SUPPORTED (never causal). C2 mechanical decision from GATE-FACTS.json
only: ALL PASS -> GO, ANY FAIL -> HOLD. C3 joint interpretation via the
two-dimensional Migration x SPEC-WEIGHT-00 table.
