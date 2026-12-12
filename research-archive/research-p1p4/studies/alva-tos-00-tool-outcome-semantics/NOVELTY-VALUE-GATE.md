# Novelty and value gate

Final disposition: `ECOSYSTEM_OUTCOME_SEMANTICS_GAP`.

Gate evidence:

- recurrence: already-satisfied/unresolved ambiguity reproduced in mini-SWE-agent, SWE-agent, and Cline;
- categories: shell command and file edit/replace (with patch behavior additionally audited);
- reproducibility: 20 zero-model fixtures, bound to exact commits;
- non-ALVA scope: all reproduced cases use external framework implementations;
- counterevidence retained: Aider distinguishes already-present replacement text and partial application; structured editors generally reject impossible edits correctly;
- strictness: `FALSE_REQUEST_SUCCESS = 0`; local success with a broader task still open is not mislabeled.

The gap is therefore a lack of consistent, explicit outcome semantics—not proof of widespread broken tools, not proof of agent utility, and not proof that RR is uniquely optimal.
