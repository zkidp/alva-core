# CONF-02R5 IR09 — additive infrastructure resume

CONF-02R5 stopped during slot 062 after a provider transport timeout. Slots
001–061 had already closed with archive-integrity PASS. Slot 062 retains its
original partial archive and infrastructure HOLD exactly as written. It is not
retried, replaced, completed, or converted into a scientific outcome.

This additive wrapper validates the frozen execution tree and the incident
boundary without reading intermediate scientific outcomes. It then executes
only the unchanged frozen schedule tail, slots 063–480, through the original
hash-bound `run_calibration.execute_slot` path. The original runner, pool,
tasks, arm assignments, prompts, tools, model, budgets, scoring, thresholds,
and evidence remain unchanged.

The old `EXECUTION-TERMINAL.json`, `run.log`, progress records, transport
records, and `raw/062` tree remain immutable. Resume state uses separately
named files. Provider credentials are accepted only through stdin and retained
only in the detached child process memory.

Completion of the tail does not authorize result aggregation, threshold
selection, delta selection, power analysis, formal N selection, formal task
generation, or formal execution. Because slot 062 is infrastructure-invalid,
the wrapper reports 479 closed scientific slot archives plus one preserved
infrastructure-invalid scheduled position; it does not claim `ALL_480_CLOSED`.
