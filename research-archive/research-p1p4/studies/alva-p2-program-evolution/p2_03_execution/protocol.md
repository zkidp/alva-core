# Incident disposition

P2-03 Execution Freeze 01 remains unchanged. Under its incident rule, a
reproducible harness exception that prevents faithful evaluator disposition
stops the whole wave.

- The first transition is not retried or replaced.
- Slots 2–64 are `NOT_STARTED_STUDY_INCIDENT`, not chain-stop failures.
- No primary chain outcome and no secondary comparison is inferred.
- Raw requests, responses, tool results, workspaces, and receipts remain in
  the private archive.
- Any repair and continuation requires a separate additive authorization.

