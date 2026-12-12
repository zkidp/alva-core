# SS1 Research Question

## Primary question

Does the compact Substrate V1 agent interface reduce model-visible interaction
burden while preserving task correctness when language semantics, compiler,
diagnostics, model, backend implementation, mutation capabilities, transaction
semantics, task statement, and verifier are held fixed?

The treatment is the agent-facing information and interaction architecture.
It is not an old-binary/new-binary comparison, ALVA/no-ALVA comparison,
TEXT/semantic-mutation comparison, or E5 replication.

## Co-primary hypotheses

1. **Correctness preservation.** Compact is non-inferior to verbose on the
   mean task-level pass fraction, using a prespecified absolute margin of 0.075.
2. **Interaction economy.** Compact reduces total model-visible API tokens per
   task by more than the 10% minimum worthwhile reduction, using the paired
   task-level log token ratio.

Both must pass for `SS1_PASS`. Correctness alone or token reduction alone is a
mixed result.

## Units and population

- target population: fresh qualified ALVA modification tasks spanning eight
  prespecified strata;
- assignment unit: task × arm × replicate session;
- inferential unit: task;
- replicate aggregation: arithmetic mean of three binary verifier outcomes per
  task and arm;
- pairing: arm-level aggregates for the same task.

## Claim boundary

A positive result would support only that the tested compact interface reduced
measured interaction burden without exceeding the prespecified correctness
loss under the tested task population and model configuration. It would not
show that semantic editing is generally superior, that ALVA improves arbitrary
coding-agent correctness, or that static wire-byte reductions equal API-token
reductions.
