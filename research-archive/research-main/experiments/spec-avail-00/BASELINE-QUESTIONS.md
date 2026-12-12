# SPEC-AVAIL-00 — Baseline Questions: information sources to audit

> Read-only audit dimensions for the first stage. For each source, ask:
> does it exist, is it machine-readable before implementation, and is it
> compiler-known?

## Information sources

```text
1. explicit structured specification
2. natural-language requirements
3. types
4. function signatures
5. invariants / contracts
6. schemas
7. acceptance tests
8. examples
9. call-site constraints
10. compiler-known semantics
11. external / domain knowledge
```

## Per-obligation audit fields (to be frozen with the protocol)

```text
Semantic obligation
Source of obligation
Machine-readable before implementation? YES/NO
Compiler-known? YES/NO
Test-only? YES/NO
Natural-language-only? YES/NO
Requires domain knowledge? YES/NO
Could stronger checking act without new specification? YES/NO
```

## Example rows (illustrative, not frozen)

```text
"premium customer priority cannot exceed 2"
  SPEC.md: YES ; type system: NO ; acceptance tests: YES ;
  compiler-known: NO ; machine-readable rule: maybe

"this field must be non-empty"
  type/refinement/schema: maybe ; natural language: maybe ;
  compiler-known: NO
```

## Decision fork this baseline feeds

```text
A. richer specification representation
B. better compiler checking
C. better test extraction
D. nothing — the information simply does not exist early enough
```

No choice is made in this seed; the audit decides.
