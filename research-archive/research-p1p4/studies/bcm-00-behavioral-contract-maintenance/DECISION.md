# Decision

Decision: **EXISTING_TOOLS_SUFFICIENT_FOR_BOUNDED_NEED**

Seven public, pinned development cases were inventoried and run to their
predeclared local dispositions. Their public requirements vary materially:
some include executable reproductions, some leave policy or API choices open,
and one is chiefly an artifact/API request. Passing upstream suites did not
mean that the requested behavior was encoded; the diff-match-patch public
reproduction remained behaviorally open while its existing repository was
runnable.

The one implemented prototype correctly binds verifier evidence to selected
source bytes, public contract bytes, and verifier identity. It fails closed on
contract changes, marks old evidence stale after source edits, preserves FAIL,
and represents timeout, missing verifier, and non-contract verifier errors as UNKNOWN. All ten deterministic
tests and the public-case replay passed their expected dispositions.

However, this is a compositional workflow guard, not a demonstrated ALVA-only
capability. Conventional executable-specification tools provide the checking
power; GitHub Checks already associate results with commit SHAs; in-toto binds
attestations to subject digests; repository review policy can protect contract
files. The prototype mainly brings those ideas into a small local loop.

No evidence here shows that an ALVA-native program representation, execution
primitive, or obligation kernel adds independent value. Full-tree binding is
also deliberately conservative: an unrelated selected-file edit makes the
receipt stale. Selective invalidation would return to the previously studied,
highly conservative ledger problem and is not reopened.

Therefore no prospective model study is proposed from this node. A future
request may revisit the question only if a real agent workflow demonstrates a
recurring failure that cannot be addressed by commit-bound CI, protected
contract sources, conventional verifiers, and digest-bound receipts.
