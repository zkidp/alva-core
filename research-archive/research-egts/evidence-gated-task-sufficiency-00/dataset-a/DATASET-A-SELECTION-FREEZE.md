# Dataset A Selection Freeze

```text
status        : DATASET_A_SELECTION_FROZEN_AWAITING_PROTOCOL_OWNER_REVIEW
terminal      : DATASET_A_SELECTION_COMPLETE
authorization : DATASET_A_MECHANICAL_ENUMERATION_AUTHORIZED
protocol      : DATASET-A-PROTOCOL.md @ bfc9a1baf879b75498745c763856d08d88157e2a
protocol SHA-256 : 42ae049e420f20be88ac26ea5b7c0c07e5af9ac369b69ab8854ef4eb7678dd98
source identities: 108; projection SHA-256 bb59ebff72f23a0c220273f4a1bbde743b569ae3da558e090c432680d8414a65
eligible      : 100
selected      : 90
semantic contents interpreted: NO
```

## Frozen record hashes

```text
65547732ab17b6cc0deeb51653b69a1fa61c2c3d858bd6685bbab1f2e1cca270  CANDIDATE-MANIFEST.json
4990009d0437af299c2d980c0489fefb29f4f35b1734c10b106604bb4edef9f2  CANDIDATE-MANIFEST.md
0786baceeb7eda5cd81f6250bec5242607a71700497ab1328f9e7a5331c0df3b  CAPTURE-MANIFEST.json
a65f3e1a1d245497baef4483295676c6e6182defeb4ac696287f409e69be931d  CAPTURE-MANIFEST.md
8f9fa592d971f15b9cedfe39b0385f8ab239eb0bddebf18bae007003414ca1b7  SELECTION.json
c95a20fac9454dec256220a670e0328dd219a7526df28bcd4f02e3384721aabe  SELECTION.md
958288058f3704072456e8b8be398c8bd92cc1d776210a1c5f4518b26d9d4d09  SELECTION-AUDIT.json
87345d2edefd34339f9d6ab917abaa03a4ec0658228c3489211b1e606c958ad4  SELECTION-AUDIT.md
```

## Execution tooling

```text
scanner SHA-256  : f071fabe5b45ecafae8bab999ea2d421c110f8ab94c04a48fca553f6902c0f79
verifier SHA-256 : 284aadcf3ba880b40a210b031bbc97328417b667639c0f61dd68d3fc25429785
Python           : 3.12.4
GitHub CLI       : 2.97.0
offline verifier : PASS
execution record SHA-256:
  128ca97a289589aa60a3ee22afaafe5dbdf721e4f28f53b2c6597f3d6112050e
```

## Raw capture boundary

Raw issue/comment/repository bytes are retained in non-Git local capture storage.
The committed capture manifest freezes every bundle/member hash; raw held-out bytes are not added to this repository.
Aggregate capture SHA-256: `9ba176538a5dba9c47dc55981b3fc071fcf0d7ad175f18d9d60a592366a14438`.

## Stage stop

```text
Dataset A semantic reading / obligation extraction : NOT AUTHORIZED
Dataset A A/B/C/D gold adjudication                 : NOT AUTHORIZED
Dataset B protocol freeze / seed acquisition       : NOT AUTHORIZED
model runs                                         : NOT AUTHORIZED
semantic capability / compiler / core work         : NOT AUTHORIZED
```
