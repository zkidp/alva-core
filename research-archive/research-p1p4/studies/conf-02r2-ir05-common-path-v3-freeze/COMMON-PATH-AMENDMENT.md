# Common-Path Conformance Amendment

This additive amendment restores the frozen CONF-00 common path. After every accepted text mutation the host automatically runs the public project check on the exact new revision. Check failure exposes `CHECK_FAIL`, skips the behavioral verifier, and may queue the one permitted CONST payload. Check success exposes `CHECK_PASS`, automatically runs the public behavioral verifier, exposes `PUBLIC_VERIFY_PASS` or `PUBLIC_VERIFY_FAIL`, and may queue the one permitted BEHAV payload. A queued payload is delivered immediately before the next provider request and never creates a request or mutation.

Manual `check` and `public_verifier` remain symmetric ordinary tools. They are audit-only for scientific event authority. A manual verifier without a current check-pass returns `CURRENT_CHECK_PASS_REQUIRED` as an ordinary result.

No hypothesis, task family, support payload content/cap, threshold grid, estimand, exact test, power plan, or formal-isolation rule changes.
