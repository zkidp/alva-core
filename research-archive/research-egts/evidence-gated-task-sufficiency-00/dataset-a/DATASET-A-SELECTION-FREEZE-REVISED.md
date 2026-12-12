# Dataset A Selection Freeze — Revised First-Survivor Audit

```text
status        : DATASET_A_SELECTION_ACCEPTED_AUDIT_HARDENED_AWAITING_PROTOCOL_OWNER_VERIFICATION
hold token    : HOLD_DATASET_A_SEMANTIC_GOLD_PENDING_FIRST_SURVIVOR_TRACE_VERIFICATION
base commit   : 049e9e8fd5c8a3ab13ad5182677bf840f9953728
date          : 2026-08-24
scope         : additive audit hardening only
```

This record does not replace or modify the original candidate, capture, or
selection bytes. It supersedes the original audit only for proof of the
first-survivor property.

## Result

```text
source traces verified           : 108/108
trace entries verified           : 276
ELIGIBLE                          : 100
NO_CANDIDATE                      : 8
selected                          : 90 = 9 x 10
first-survivor trace verification : PASS
selection changed                 : NO
capture hashes changed            : NO
GitHub API access                 : NOT PERFORMED
enumeration / capture rerun       : NOT PERFORMED
semantic contents interpreted     : NO
```

## Preserved original selection records

```text
c3304ff9209e2d80d1e9281de91b3639b4c52ad5ba37ff8ba750b2546b4517d6  DATASET-A-SELECTION-FREEZE.md
65547732ab17b6cc0deeb51653b69a1fa61c2c3d858bd6685bbab1f2e1cca270  CANDIDATE-MANIFEST.json
4990009d0437af299c2d980c0489fefb29f4f35b1734c10b106604bb4edef9f2  CANDIDATE-MANIFEST.md
0786baceeb7eda5cd81f6250bec5242607a71700497ab1328f9e7a5331c0df3b  CAPTURE-MANIFEST.json
a65f3e1a1d245497baef4483295676c6e6182defeb4ac696287f409e69be931d  CAPTURE-MANIFEST.md
8f9fa592d971f15b9cedfe39b0385f8ab239eb0bddebf18bae007003414ca1b7  SELECTION.json
c95a20fac9454dec256220a670e0328dd219a7526df28bcd4f02e3384721aabe  SELECTION.md
958288058f3704072456e8b8be398c8bd92cc1d776210a1c5f4518b26d9d4d09  SELECTION-AUDIT.json
87345d2edefd34339f9d6ab917abaa03a4ec0658228c3489211b1e606c958ad4  SELECTION-AUDIT.md
128ca97a289589aa60a3ee22afaafe5dbdf721e4f28f53b2c6597f3d6112050e  DATASET-A-EXECUTION.md
```

## Additive audit-hardening records

```text
366be13aca80f68d26195d1365d16e26b4d76c6a5b8c3b9fd2120f93241f4a97  FIRST-SURVIVOR-TRACE-AUDIT.json
85a91195c06ea4fda92d08e7446f3b27d96eb77739a5ea2a030d4ee82f6e2629  FIRST-SURVIVOR-TRACE-AUDIT.md
9e424b957c9a0d0c45571804d32656a58fc10be1e406b1aaffde7058cc26ff96  SELECTION-AUDIT-REVISED.json
57bcd5cee075c50575c5be06930ed84d077ddec876ef85cc06f3bfe57128dcab  SELECTION-AUDIT-REVISED.md
b8c3b783fac85c2a98ee3f3cfda26c48cd45da583c3ac9126ee2a14be6a0e871  FIRST-SURVIVOR-TRACE-AUDIT-ERRATUM.md
```

## Tool identities

```text
acquisition scanner (UNCHANGED):
  f071fabe5b45ecafae8bab999ea2d421c110f8ab94c04a48fca553f6902c0f79
original verifier @ 049e9e8:
  284aadcf3ba880b40a210b031bbc97328417b667639c0f61dd68d3fc25429785
revised trace-aware verifier:
  915440f38cb5d9e20f089bc9bec2dfce9ecbceef37610f344aa5714dc696de68
```

Raw-capture aggregate SHA-256 remains:
`9ba176538a5dba9c47dc55981b3fc071fcf0d7ad175f18d9d60a592366a14438`.

## Stage boundary

```text
Dataset A mechanical selection : ACCEPTED; AUDIT HARDENING COMPLETE
Dataset A semantic reading     : NOT AUTHORIZED
Dataset A gold adjudication    : NOT AUTHORIZED
Dataset B seed acquisition     : NOT AUTHORIZED
model runs                     : NOT AUTHORIZED
compiler / core / capability   : NOT AUTHORIZED
```
