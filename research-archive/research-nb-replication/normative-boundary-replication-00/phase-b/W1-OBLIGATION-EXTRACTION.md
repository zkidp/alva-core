# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase B: W1 Obligation Extraction

```text
workload   : W1
candidate  : C01 — mitchellh/mapstructure#249
title      : Slice or Map not decoded
bundle     : phase-a/bundles/C01
hash gate  : PASS
```

## Authoritative semantics (title + body)

```text
If a field is a slice of structs they are not decoded, instead it stays a
slice of that type. Same goes for maps. (See example link.)
```

## Extracted obligations (atomic; frozen authoritative order)

### W1-O1

```text
statement:
  When decoding into a struct field whose type is a slice of structs (or a
  map), the decoder must populate the slice/map elements from the source
  (decode each element into the target element type) rather than leaving
  the field undecoded as the raw type.

authoritative source(s): title; body (first paragraph)
supporting source(s)   : comment c1 (maintainer: intended default, open to
                         an option); comment c2/c3; repo snapshot

missing-info labels:
  MISSING_DOMAIN_BOUNDARY   (qualifying)
    - the rule ("decode slice-of-structs / map fields") is stated, but the
      complete set/boundary of domain cases to which it applies (container
      shapes, nesting, pointer elements, key types) is not determined.

gate result: QUALIFIES
```

## Gate

```text
1 extracted obligation; 1 qualifying -> primary = W1-O1
```
