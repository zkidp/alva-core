# BCM-00 development exploration report

## Outcome

The exploration is complete. The bounded decision is
`EXISTING_TOOLS_SUFFICIENT_FOR_BOUNDED_NEED`.

One useful workflow invariant was demonstrated: verification evidence should
not be presented as current unless the selected source bytes, authorized
public-contract bytes, and verifier identity still match the execution that
produced it. The prototype enforces this locally and preserves PASS, FAIL,
stale, contract-change, timeout, unsupported, and verifier-error states.

This does not establish an independent ALVA mechanism. Existing executable
specification tools supply the checking power, while commit-bound CI,
protected contract paths, and digest-bound attestations cover the underlying
evidence/provenance needs. The implementation is retained as a research-side
reference, not proposed for Core.

## Real development cases

Seven public repositories were used from previously byte-captured, pinned
pre-change snapshots. No case was chosen from a reference patch.

| Case | Public requirement | Version | License | Local disposition |
|---|---|---|---|---|
| BCM-C03 | YAML leading-space multiline round-trip | `f6f7691b...` | MIT/Apache-2.0 | upstream suite PASS |
| BCM-C04 | reject direct-ancestor TOML redefinition | `011fa2bc...` | MIT | upstream suite PASS |
| BCM-C05 | preserve access to `Validate` error | `7c334e52...` | MIT | upstream suite PASS |
| BCM-C06 | RFC3339 leap-second strictness/policy | `a79ff980...` | MIT | 323 upstream tests PASS |
| BCM-C08 | textual patch preserves requested line break | `62f2e689...` | Apache-2.0 | public reproduction EXPECTED FAIL |
| BCM-C09 | mask secret variables in remote URLs only | `37898d91...` | MIT | focused upstream suites PASS |
| BCM-C10 | reusable `term.Terminal` test implementation | `61bf393c...` | MIT | upstream suite PASS |

The exact URLs, archive digests, commands, and limitations are in
`CASES.json`. Passing existing suites is not treated as satisfying an issue
whose behavior is not encoded by those suites. Several public requests also
contain policy or API ambiguity; the prototype does not resolve it.

## Prototype and demonstrations

Ten deterministic tests passed. They cover:

- behavior-preserving modification followed by fresh verification;
- behaviorally incorrect source;
- unrelated selected-file change;
- unauthorized weakening of contract bytes;
- timeout and unsupported verifier;
- non-contract verifier failure;
- stale evidence; and
- receipt tampering; and
- verifier-identity changes that require reverification.

The prototype was also applied to the exact public diff-match-patch snapshot
and public issue reproduction. The reproduction produced FAIL, was correctly
recognized as `CURRENT_FAIL`, and became `STALE_EVIDENCE` after the selected
source changed. No reference or hidden material entered the run.

## Conventional tools tried

- pytest 9.0.2: two executable tests PASS;
- Hypothesis 6.138.15: property trial PASS;
- icontract 2.7.1: invalid precondition rejected as expected.

GitHub Checks, in-toto Statement v1, and CODEOWNERS/protected review were
reviewed against their official specifications. They were not falsely reported
as locally deployed integrations.

## Boundaries and limitations

- Full selected-tree binding is conservative: unrelated selected-file changes
  stale the receipt.
- The receipt digest is not a cryptographic signature or trusted attestation.
- The verifier command is trusted configuration; the prototype does not
  sandbox it.
- Contract provenance is recorded but not adjudicated automatically.
- Contract completeness and task correctness remain outside the guarantee.
- No selective dependency invalidation, static ledger, diagnostic repackaging,
  Core primitive, semantic navigation, or language change was implemented.

## Completed and not completed

Completed: prior-node audit, seven public cases, local conventional-tool
trials, one runnable research-side prototype, ten deterministic tests, one
public-case replay, overlap analysis, and bounded decision.

Not performed: Paper 1 edits, new paid treatment/baseline runs, reference-patch
inspection, hidden-evaluator use, private-material publication, Core changes,
or a follow-on prospective study. No next study is proposed because an
independent gap was not established.

Codex assisted with inspection, implementation, testing, and drafting. The
node is not described as zero-model development. Experimental provider
generation calls were zero.
