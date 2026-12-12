# SS2 Information-Equivalence Contract

A compiler event first produces one canonical object conforming to
`SS2-DIAGNOSTIC-ATOM-SCHEMA.json`. Arm P receives a deterministic plain-text
serialization; Arm S receives deterministic structured JSON. Both are derived
from the same in-memory object and must round-trip to the same multiset of:

- diagnostic code;
- cause;
- affected entity;
- module and source span;
- typed fact tuples `(kind, subject, value)`.

Ordering, punctuation, field labels, and JSON syntax are representational and
may differ. Targets, callers, callees, repair values, impact closure, rankings,
and repair steps are forbidden in both arms unless already present as atoms in
the canonical diagnostic.

Before calibration, a zero-model serializer validator must generate both
forms, parse both back to canonical atoms, and require multiset equality over
the entire admitted diagnostic corpus. Any mismatch is
`HOLD_SS2_INFORMATION_EQUIVALENCE_FAILURE`.
