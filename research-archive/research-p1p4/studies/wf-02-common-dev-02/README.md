# WF02-COMMON-DEV-02

This additive package schedules exactly one new W02-1 / T development integration. It is not a retry or replacement for DEV-01.

The runner loads `studies/wf-02-tool-result-delivery-repair/workflow.py` directly from the configured repository-relative and execution-absolute path with `importlib`, verifies its SHA-256, verifies the source file of `execute_call`, and explicitly assigns that module to the reused common runner. Python module search order cannot select the operative adapter.

The task, prompt, model, acceptance, source start, input counting path, fallback, and all budgets are unchanged from DEV-01. DEV-01 history and every other run output remain unavailable to the model. T has no `observe` tool.
