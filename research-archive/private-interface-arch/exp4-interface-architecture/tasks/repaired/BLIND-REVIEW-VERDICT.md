# VERDICT

## T1
CONSISTENT - The fixture has exactly the single `save` call site in `run1`, the checkspec rules (entity exists, inc call in run1, save count 1, literal 1) match the statement's delta, and the reference adds pure `inc` returning `x + 1` and uses it at that site.

## T2
CONSISTENT - The fixture defines `save` with exactly three call sites in `apply1`/`apply2`/`apply3`, the checkspec requires `save` absent, `persist` present, and `persist` used (save count 0) in all three, and the reference performs exactly that rename everywhere including the export.

## T3
CONSISTENT - The fixture has an empty `Config` record with exactly two constructor sites, the checkspec requires literal `1` in both constructor functions, and the reference adds the `flag` (i64) field and sets it to `1` in both sites.

## T4
CONSISTENT - The fixture's `Request` record (with `name`) and two `m4b` consumers match the statement, the checkspec requires literal `1` in `new_request`, no `len` calls, and field access in both consumers, and the reference adds `timeout` (i64), sets it in the constructor, and reads it in both consumers.

OVERALL: PASS
