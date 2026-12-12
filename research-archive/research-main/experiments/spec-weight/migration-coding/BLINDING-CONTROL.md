# BLINDING-CONTROL — UNBLIND-KEY sealing record

> Status: SEALED (2026-08-22). Operational blinding control for the
> SPEC-WEIGHT migration-coding study.

## Decision (user, 2026-08-22)

The unblinding key is sealed **outside** the repository and removed from the
live branch HEAD. Git history is intentionally **NOT rewritten**: provenance
commits `9797b41`, `c585025`, `160ed07` remain intact, and the key's prior
presence in the private provenance repo is a documented fact, not a defect.

## Record

```text
original frozen commit containing key: 160ed07
key SHA-256: 6A3F1AE68015279E5595CE0340FE518C7D7854BDF5DDCD9248CAD2008E86126A
sealed external locations:
  server  /home/ubuntu/replay/spec-weight-sealed/UNBLIND-KEY.json (chmod 600)
  local   <workspace>/tmp/spec-weight-sealed/UNBLIND-KEY.json
          (outside any git repo; tmp/ is gitignored)
removed from live branch HEAD at commit: deead02
history intentionally NOT rewritten: yes
```

## Standalone blind bundle (what Session A receives)

```text
spec-weight-blind-20260822/
  MIGRATION-CODING-PROTOCOL.md
  BLIND-MANIFEST.json
  BLINDED-CASES/           (136 cases)

package: SPEC-WEIGHT-BLIND-CODING.tar.gz
SHA-256: 1268A47B42759F67E78179B50455F5273A5EC2A22E214CD173EE8FEBE8242A1D
```

Session A receives only this bundle. It does not receive: the git repository,
GitHub access, `UNBLIND-KEY.json`, SPEC-WEIGHT README/governance, research
hypotheses, FORMAL/CONFIRMATORY papers, addressability audit, or Session B
outputs.

## Unblinding rule

The key may be opened only after BOTH are frozen:

```text
SESSION_A_FROZEN = true   (BLIND-CODING.json + CODING-FREEZE.json)
SESSION_B_FROZEN = true   (GATE-FACTS.json + AUDIT-FREEZE.json)
```

After unblinding, only descriptive reconstruction is permitted
(observed residual-profile shift); no causal migration claims.

## Unblinding record (Session C, 2026-08-22)

```text
SESSION_A_FROZEN = true   (BLIND-CODING.json + CODING-FREEZE.json, 136/136)
SESSION_B_FROZEN = true   (GATE-FACTS.json + AUDIT-FREEZE.json)
key opened at commit:     (see session C commit below)
key SHA-256:              6A3F1AE68015279E5595CE0340FE518C7D7854BDF5DDCD9248CAD2008E86126A
results:
  MIGRATION-SUMMARY.json / MIGRATION-REPORT.md   (C1, NOT_SUPPORTED)
  SPEC-WEIGHT-00/DECISION.md                     (C2, HOLD; C3 joint interpretation)
```
