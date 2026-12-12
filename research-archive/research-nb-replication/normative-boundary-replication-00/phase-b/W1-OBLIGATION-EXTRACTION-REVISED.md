# NORMATIVE-BOUNDARY-REPLICATION-00 — W1 Obligation Extraction (Revised)

```text
workload   : W1
candidate  : C01 — mitchellh/mapstructure#249
title      : Slice or Map not decoded
hash gate  : PASS
```

## Authoritative material (title + body)

```text
"If a field is a slice of structs they are not decoded, instead it stays a
slice of that type. Same goes for maps. (See example link.)"
```

This is an observation/problem statement about CURRENT behavior. It does
NOT assert a required replacement behavior.

## Extracted obligations (revised)

```text
NONE.

explicit required replacement behavior: NOT ESTABLISHED from title/body.
The previously extracted W1-O1 ("decoder must populate slice/map elements")
is INVALID: it inferred a required inverse behavior from a descriptive
report, violating the frozen guess/invent prohibition.
```

Supporting note: comment c1 (maintainer) states the current default is
intended and only an option is conceivable; it cannot supply a "must decode
by default" requirement (supporting evidence never becomes authoritative).

## Gate

```text
0 valid atomic obligations
-> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
```
