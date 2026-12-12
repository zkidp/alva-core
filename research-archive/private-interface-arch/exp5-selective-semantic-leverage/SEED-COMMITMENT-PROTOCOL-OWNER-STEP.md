# Secret-seed commitment — protocol-owner step

> Status: **REQUIRES INDEPENDENT PROTOCOL OWNER**
> Governance freeze record: `E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE-RECORD.json`
> (commit `60ed2c3`)

## 1. Who must run this

The independent protocol owner — **not** Author A, Author B, Reviewer C, or
the execution agent. The seed must remain private to the protocol owner until
after candidate bytes and qualification decisions are frozen.

## 2. Command

Run from the repository root:

```powershell
python exp5-selective-semantic-leverage/simulation/_seed_commitment_internal.py `
  --write-custody "%USERPROFILE%\Documents\E5-Seed-Custody\E5-FORMAL-SELECTION-SEED.txt" `
  --protocol-owner-identity "<your identity>"
```

The custody path must be **outside** the repository (the script rejects
in-repo paths).

## 3. What happens

```text
- a 256-bit seed is generated from the OS cryptographic random source
- the seed is written ONLY to the custody path (outside the repo)
- the seed is printed ONCE to your terminal for private retention
- the commitment artifact
  exp5-selective-semantic-leverage/E5-FORMAL-SELECTION-SEED-COMMITMENT.json
  is written, containing only:
    seed_commitment = SHA256("E5-FORMAL-SELECTION-SEED-v1\n" + seed_hex)
    bound SHA-256 of the six frozen governance inputs
    bound_governance_freeze_record_sha256 =
      SHA-256 of E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE-RECORD.json
    commitment_timestamp
    protocol_owner_identity
```

## 4. You must then

```text
1. retain the printed seed privately (never commit it, never paste it into
   an author/reviewer thread)
2. commit the commitment artifact:
   git add exp5-selective-semantic-leverage/E5-FORMAL-SELECTION-SEED-COMMITMENT.json
   git commit -m "e5: secret-seed commitment (SHA-256 only; seed retained privately)"
3. keep the custody file until the reveal step
```

## 5. Do NOT

```text
- commit or share the seed hex
- run this script in an author/reviewer session
- modify the frozen governance bytes
```

## 6. After commitment

The protocol owner reviews the commitment artifact binding; only then is
Author A authorized to begin C001-C216 construction.
