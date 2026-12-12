# Next pilot gate

P3-01 model execution remains `NOT_AUTHORIZED` until all of the following are
frozen and independently validated:

- exact Research prototype/runner commit and Python runtime;
- six private task/acceptance/baseline/reference hashes;
- baseline intended failure, reference PASS, partial-mutant rejection, and
  common regression PASS for every task;
- byte-identical S0/S1 public task and initial source inputs;
- shared read/search/check/test/finish schemas and response-delivery policy;
- S0 exact-edit semantics and S1 transaction semantics;
- perturbation timing and concurrent revision bytes for the three predeclared
  stale cases;
- model, reasoning, request/tool/token/output-byte/wall/time limits, execution
  order, stop rules, and no-retry rule;
- host-side definitions for all primary and secondary outcomes;
- a zero-model cross-layer replay for both arms, including conflict, duplicate,
  malformed argument, incomplete response, and action-tail termination gates.

Passing this gate permits only a small developmental pilot fixed before the
first model request. It does not authorize confirmatory inference, language
redesign, task replacement, or mechanism tuning on the held-out tasks.
