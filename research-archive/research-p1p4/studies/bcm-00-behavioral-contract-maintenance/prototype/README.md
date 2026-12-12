# Revision-bound verification receipt prototype

This research-side prototype addresses one bounded question: whether a
behavioral-verification result still applies to the exact program and public
contract currently under modification.

It records:

- the exact source-tree digest selected by `subject_paths`;
- the exact contract digest and its public source URI;
- verifier command and resolved executable identity;
- PASS, FAIL, or explicit UNKNOWN outcome;
- output digests and bounded output tails; and
- a receipt digest for accidental-tamper detection.

`assert-current` rejects evidence after any selected source change. A changed
contract yields `SPEC_CHANGED_REVIEW_REQUIRED`, not a fresh PASS. Timeout,
missing verifier, and mutation during verification remain UNKNOWN.

This is not a signature scheme, trusted remote attestation, semantic
dependency analysis, obligation ledger, test generator, or proof of contract
completeness. Full-tree binding intentionally makes unrelated selected-file
edits stale; that conservatism is an observed limitation, not hidden precision.

Run the deterministic tests with:

```powershell
python -m unittest discover prototype/tests -v
```
