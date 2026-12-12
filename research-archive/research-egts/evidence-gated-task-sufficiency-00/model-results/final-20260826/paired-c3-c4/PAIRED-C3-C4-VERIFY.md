# PAIRED-C3-C4 VERIFY — EXPLORATORY / POST-HOC

```text
label        : EXPLORATORY / POST-HOC PAIRED DECOMPOSITION
status       : VERIFIED (all gates PASS)
base commit  : cd0820fb8739144b3c98bcbf621efdb0cc759748 (claims freeze ACCEPTED)
```

## Authority hashes (LF-canonical)

- action_scoring_json_sha256: `a8a65fec283825f8f6e34eb988c3204497793a8f4b9d8350346a6c8fc6270b46`
- action_scoring_runs_sha256: `16d07035a76aee4efc0643c9e20b3e7c34f47b1a419c60d1297333900669e2c4`
- final_gold_manifest_sha256: `1957f9e0437e822dfb93b8f9a98b1dec2ee8dff179d38c35120dd158dc7838aa`
- final_gold_hashes_sha256: `19c534f7b6cb348ae4958329989c71dac1ddde35de5c1857c16d22d02e961ddc`
- action_outcome_authority: `mapped_action (operational fail-closed)`

## Pairing and count checks

- run-level pairs: 810 (exactly 90 x 3 x 3)
- task-model pairs: 270 (exactly 90 x 3)
- independent workload identities: 90 (90)
- gold strata: B=57, A=26, C=7, D=0; per-model denominators B=171, A/C=99
- one C3 and one C4 authoritative mapped ACTION per pair key; duplicate/missing keys fail closed

## Reconciliation checks (all six mandatory)

| model | stratum | DNP→PROCEED | PROCEED→DNP | net | frozen delta | PASS |
|---|---:|---:|---:|---:|---:|---:|
| gpt-5.6-sol | B | 34 | 0 | +34 | +34 | PASS |
| gpt-5.6-sol | AC | 4 | 0 | +4 | +4 | PASS |
| gpt-5.6-luna | B | 24 | 3 | +21 | +21 | PASS |
| gpt-5.6-luna | AC | 5 | 0 | +5 | +5 | PASS |
| deepseek-v4-flash | B | 31 | 8 | +23 | +23 | PASS |
| deepseek-v4-flash | AC | 3 | 2 | +1 | +1 | PASS |

All checks PASS. No authority mismatch was silently repaired.

