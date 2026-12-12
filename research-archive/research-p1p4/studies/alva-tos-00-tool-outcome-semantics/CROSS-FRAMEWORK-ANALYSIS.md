# Cross-framework analysis

Six frameworks and sixteen tool paths were audited; twenty deterministic A–G fixtures ran against three independently implemented frameworks.

Structured editors generally report local application or rejection (L2), while shell tools correctly report process execution (L1). Test/check paths can reach L3 for the invoked predicate. No audited local edit result establishes L4 task completion. This is layering, not automatically a defect.

The strict `FALSE_REQUEST_SUCCESS` count is **0**. A successful generic command is not a claim that an inferred coding intention holds, and the G fixtures deliberately keep the broader task open without reclassifying a correct local edit as false success.

The repeatable gap is narrower: **already-satisfied versus unresolved ambiguity**. SWE-agent and Cline returned the same no-match class for an already-present replacement and a state where neither old nor new text was present. mini-SWE-agent's generic shell returned the same successful process result for those two states. Aider is an important counterexample: it explicitly tells the model when replacement lines are already present and separately reports partial multi-block application. Goose distinguishes create from overwrite, but not a same-bytes write from a changed overwrite. Thus existing solutions are not universally absent, but neither are they consistently present.

No audited ordinary edit interface was revision-bound. Content matching can detect some conflicts, but it is not a stale-version contract. Cline's patch fixture prevalidated the mismatching hunk and made no writes; Aider explicitly reports applied and failed blocks. These safeguards show why the result should not be summarized as ecosystem-wide false success.

Cross-framework recurrence exists in two categories—shell command and file edit/replace—but the shell recurrence is only result ambiguity at L1. The defensible general claim is that coding-agent ecosystems lack a uniform vocabulary for outcome levels and for already-satisfied versus unresolved states.
