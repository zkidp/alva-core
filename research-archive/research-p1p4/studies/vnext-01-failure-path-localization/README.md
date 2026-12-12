# VNext-01: Failure-path localization and executable path witnesses

Status: `COMPLETE WITH BINARY-BYTE LIMITATION`

This additive post-V2 developmental study localizes frozen SS2 and SS3 failure
trajectories and tests whether the SS3 S06/S07 target states can be reached
through the frozen per-file `transactional_text_patch` operation. It changes no
V2 result, disposition, population, or metric.

The analysis makes zero model calls. Hidden intention oracles and `Tstar` are
used only evaluator-side to classify frozen results and construct existence
witnesses; they are not presented to an agent.

## Reproduction

The repository must be at
`8add653f3026ffe24ffdb281888e208368ffa69a` before the additive study files are
applied. Run the analysis under Linux because the evaluated ALVA binary is a
Linux executable:

```text
python3 analyze_vnext01.py \
  --repo-root <repository> \
  --binary <alva-linux-binary> \
  --validated-start-head 8add653f3026ffe24ffdb281888e208368ffa69a
python3 validate_vnext01.py
```

The replay used a source-identical build from `alva-core` commit
`c4bcfb8c092a2e54736b7d7955a63e5dc2d72566` with Rust 1.89 and
`cargo build --release --locked`. Its bytes do not match the frozen experiment
binary. That limitation is bound into the result and prevents treating the
path replay as an exact-byte reproduction. The frozen formal outcomes remain
authoritative.

See `VNext-01-FAILURE-LOCALIZATION.md` for findings and claim boundaries.
