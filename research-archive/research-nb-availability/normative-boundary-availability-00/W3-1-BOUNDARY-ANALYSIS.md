# NORMATIVE-BOUNDARY-AVAILABILITY-00 — Boundary Analysis: W3-1

```text
obligation_id     : W3-1
blocking_boundary : driver.Valuer unwrapping rule (when validation operates
                    on the actual value vs the Valuer result)
frozen search     : SEARCH-UNIVERSE-MANIFEST.md (W3 ozzo snapshot)
```

## boundary_class

```text
BOUNDARY_EXISTS_BUT_UNLINKED
```

## Evidence considered

```text
- README.md §"Types Implementing sql.Valuer" (frozen pre-T0):
  "If a data type implements the sql.Valuer interface (e.g. sql.NullString),
  the built-in validation rules will handle it properly. In particular, when
  a rule is validating such data, it will call the Value() method and
  validate the returned value instead."
  This is the COMPLETE normative boundary: maintainer-authored API
  documentation, physically present in the frozen snapshot, stating the
  unwrapping rule.
- util.go doc comment (API documentation) restates the rule: "If the value
  implements driver.Valuer, it will deal with the value returned by the
  Value() method instead."
- The issue (W3-1) does NOT surface or link these artifacts; the supporting
  comment c3 explains the rule post-hoc.
```

## Decision trace

```text
A complete + surfaced          : NO (boundary not in the task-facing corpus)
B complete + unsurfaced        : YES (complete boundary exists in README
                                 §sql.Valuer + util.go doc comment, both
                                 admissible pre-T0 artifacts; the obligation
                                 does not surface/link them)
C some normative content       : n/a (B already satisfied)
D/E/F                           : n/a
```

## authority status / surfaced_or_not

```text
README + util.go doc comment = documentation/API documentation (admissible);
Indirect implementation = witness (not normative).
surfaced_or_not: NOT_SURFACED (the issue does not link the documented rule).
```

## Note

```text
The reported "bug" is therefore a question about whether the DOCUMENTED rule
should change, not a case of an absent boundary: the boundary existed pre-T0
in the project's own documentation but was not surfaced by the issue.
```
