# Failure families

- `CROSS_MODULE_CONTRACT_MISMATCH`: a public entry point calls an evolved cross-module contract with incompatible arguments.
- `MISSING_CALLER_PROPAGATION`: an option exists but is not propagated through a multi-level public call chain.
- `STATE_UPDATE_ORDERING`: source-visible update and observation operations occur in the wrong order.
- `PUBLIC_BEHAVIORAL_MISMATCH`: a locally plausible implementation violates a public boundary relation.

The catalogue contains six distinct task/code domains in each family and 24 distinct task-family labels. These labels describe prospective construction strata, not independent confirmatory populations.
