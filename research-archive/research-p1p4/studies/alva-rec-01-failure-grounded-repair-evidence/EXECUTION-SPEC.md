# Execution protocol

The 24 snapshots each branch into BASELINE, FACTS_TEXT, and STRUCTURED_SLICE. All arms share the frozen source, task, common snapshot text, prompt, tools, budget, provider, model, action drain, and final evaluator. Treatment text is the only arm difference.

Stage 1 contains the first four snapshots and 12 runs. Its continuation gate examines only common-path execution validity and must not inspect arm correctness. If mechanically valid, Stage 2 executes the remaining 60 predeclared slots. Runs are fresh, write-once, non-retried, and non-replaced. Raw responses are written before parsing.
