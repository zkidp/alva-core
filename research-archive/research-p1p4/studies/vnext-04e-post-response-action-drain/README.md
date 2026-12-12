# VNext-04E post-response action drain

Additive host/orchestration implementation of one rule: provider/token budgets
admit new model requests, but do not veto legal actions already returned in a
completed response.

The frozen 04B runner is unchanged. `run_drain.py` delegates every other
behavior to it and replaces only its response-loop function. No model was
called during implementation or qualification.
