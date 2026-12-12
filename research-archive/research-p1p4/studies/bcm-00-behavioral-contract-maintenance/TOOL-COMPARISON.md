# Conventional-tool comparison

The exploration tested, rather than assumed, three conventional
specification mechanisms. `pytest 9.0.2` executed example contracts;
Hypothesis 6.138.15 exercised a property across generated inputs; and
icontract 2.7.1 rejected a violated precondition. These tools improve the
strength or executability of a supplied specification. They do not determine
that the supplied specification is authoritative or complete.

Official documentation: <https://docs.pytest.org/en/stable/>,
<https://hypothesis.readthedocs.io/>, and
<https://icontract.readthedocs.io/>.

Existing workflow/provenance mechanisms already cover most of the proposed
evidence-maintenance behavior:

- GitHub check suites and check runs are associated with a repository commit
  and SHA: <https://docs.github.com/en/rest/guides/using-the-rest-api-to-interact-with-checks>.
- An in-toto Statement binds an attestation to subjects identified by required
  artifact digests: <https://in-toto.io/Statement/v1>.
- CODEOWNERS plus protected-branch review can require review for designated
  test or contract paths:
  <https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners>.

The prototype's narrow convenience is to expose the same distinctions inside
a local agent edit loop: `CURRENT_PASS`, `CURRENT_FAIL`, `STALE_EVIDENCE`,
`SPEC_CHANGED_REVIEW_REQUIRED`, and explicit UNKNOWN states. It does not add a
new checker, infer affected contracts, or establish trust comparable to signed
attestation. Its receipt digest detects accidental modification only.

## Overlap and possible increment

| Capability | Conventional coverage | Prototype increment | ALVA-specific? |
|---|---|---|---|
| Execute examples/properties/contracts | pytest, Hypothesis, icontract | none | no |
| Bind result to code version | CI/check run commit association; attestation subject digest | local pre-dispatch assertion | no |
| Prevent silent contract weakening | protected paths/review policy | exact authorized contract-byte check | no |
| Preserve timeout/unsupported uncertainty | runner exit/status conventions | normalized UNKNOWN states | no |
| Infer which contracts require recheck | ecosystem-specific selection tools | deliberately unsupported | not established |
| Maintain authority across agent revisions | repository review and provenance composition | local convenience receipt only | not established |

The evidence therefore supports a useful integration requirement, but not an
independent ALVA mechanism. A normal agent host can compose current-source
tests, commit-bound CI, protected contract paths, and digest-bound attestations
without changing the programming language or introducing an obligation
kernel.
