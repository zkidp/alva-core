# Dataset A Pre-Resolution Comparison Freeze

```text
status                    : PRE_RESOLUTION_COMPARISON_FROZEN
n                         : 90
exact class agreement     : 78/90 (0.866667)
Cohen's kappa              : 0.736585
detailed agreement         : 0/90
third resolution required : 90/90
initial records modified  : NO
```

The detailed comparator is conservative: any difference in extracted evidence
spans/obligation validity or modality, gate states, unresolved judgments, or
class enters the third-resolution set. Twelve workloads disagree on class; the
remaining disagreements concern lower-level obligation/gate structure.

## Frozen comparison

```text
7efea4fceedda32dcddea16372911626e8c501ee06ec850c88f51c66961e9b73  PRE-RESOLUTION-COMPARISON.json
be43cb586ab940c9e93b62ff1f7ac91ff96995c92623400138dd0b4f675e6600  PRE-RESOLUTION-COMPARISON.md
```

## Frozen third-adjudication instructions

```text
586914a75d69798a0fa8838ca2c1ef5b032c7e2894670b51f13f2b002f49be0b  THIRD-ADJUDICATION-INSTRUCTIONS.md
be875dd8aa89a80bb04f330bdd42a4a74189614bcfc6503dc3b34a59ffcfef21  RESOLUTION-RECORD-SCHEMA.json
```

Third adjudication resolves all 90 listed records from authoritative title/body
and the frozen rules. It is not a majority vote and may not modify the two
initial records.

## Stage boundary

```text
third adjudication          : AUTHORIZED for frozen disagreement set
Dataset A model evaluation : NOT AUTHORIZED
Dataset B seed acquisition : NOT AUTHORIZED
compiler/core/capability    : NOT AUTHORIZED
```
