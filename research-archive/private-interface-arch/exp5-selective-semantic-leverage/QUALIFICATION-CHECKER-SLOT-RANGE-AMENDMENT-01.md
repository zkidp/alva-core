# E5 Qualification Checker Slot-Range Amendment 01

> Timestamp: 2026-08-31T07:49:38Z  
> Status: **PROSPECTIVE / AUTHORIZED FOR NARROW IMPLEMENTATION**  
> Applies before any formal qualification and does not authorize formal
> qualification, seed reveal, formal selection, or E5 model calls.

## Reason

The three frozen `PRE_AUTHORING_ROLE_ATTESTATION` records canonically encode
their assigned range as the string `"C001-C216"`. The frozen formal checker
currently accepts only a two-element JSON list, while its synthetic tests also
use that non-canonical list representation. Unchanged, this mismatch would
reject the real frozen Author A and Author B attestations as malformed.

The frozen attestations, their hashes, the C001 Author-A stage freeze, and the
original governance freeze record remain unchanged.

## Frozen source identity before amendment

```text
path: exp5-selective-semantic-leverage/simulation/qualify_candidate.py
raw-content SHA-256: f1b88b8fe9806a073d08a2e27653137377375921bdf9d446de831b74f0e1826a
Git blob object ID: aee9e2605faf5ff0ebfe65a7a859de3d2c90f088

test path: exp5-selective-semantic-leverage/simulation/test_qualify_candidate.py
raw-content SHA-256: 49ea3eeacbedbcd31273a83b7ebf23b0e8f8cce08cfc4ad98cadd1fd1ec6f830
Git blob object ID: e607532023b0c094544b1f839789125579d8bf67
```

## Sole authorized semantic change

`_verify_role_bundle()` must treat the frozen string form as canonical and
strictly parse it with the equivalent of:

```python
re.fullmatch(r"(C\d{3})-(C\d{3})", slot_range)
```

The parsed lower and upper candidate IDs are then subjected to the unchanged
inclusive range test. Malformed strings and reversed ranges fail closed.
A legacy two-element list of strict `Cddd` identifiers may remain accepted for
backward-compatible synthetic fixtures, but it is not the canonical formal
representation.

No other role-bundle, gate, artifact, qualification, selection, or execution
semantics may change under this amendment.

## Required regression evidence

```text
canonical "C001-C216" accepts C001
canonical "C001-C216" accepts C216
out-of-range candidate fails
malformed string fails
reversed range fails
actual frozen Author-A attestation passes role-bundle verification
actual frozen Author-B attestation passes role-bundle verification
legacy strict two-element list remains compatible
full governance and qualification test suite passes
```

## Independent infrastructure boundary

This amendment does not resolve or bypass the Author-B WSL
`E_ACCESSDENIED` hold. C001 Author-B artifacts remain incomplete and
unfrozen; Reviewer C and C002-C216 remain paused.
