# NORMATIVE-BOUNDARY-REPLICATION-00 — Phase B Semantic Extraction Erratum

```text
status:
  NORMATIVE_BOUNDARY_REPLICATION_00_PHASE_B_PENDING_SEMANTIC_EXTRACTION_ERRATUM

date: 2026-08-24

affected:
  W1-OBLIGATION-EXTRACTION.md
  W2-OBLIGATION-EXTRACTION.md
  W4-OBLIGATION-EXTRACTION.md
  BOUNDARY-BLOCKED-GATE-APPLICATION.md
  PRIMARY-OBLIGATION-FREEZE.md
  PHASE-B-FREEZE.md
```

## W1

```text
Original extraction inferred a required inverse behavior
("decoder must populate slice/map elements") from a descriptive
current-behavior report ("slice of structs are not decoded; same for
maps"). The authoritative title/body supplies NO replacement behavior.
The maintainer comment (supporting) states the current default is intended
and only an option is conceivable — it cannot support "must decode by
default".

Corrected:
  W1 authoritative material = observation/problem statement exists;
  explicit required replacement behavior = NOT ESTABLISHED from title/body;
  W1-O1 as written = INVALID (inferred desired behavior; violates the
  guess/invent prohibition);
  W1 -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION.
```

## W2

```text
O1 preserves conditional v2 modality ("If we were to ever consider a v2")
and does not establish a missing API contract from authoritative text: the
core semantics ("always treat every variable as addressable by default so
pointer comparers/transformers can be used") ARE given; implementation/
exposure/edge-case detail does not create MISSING_API_CONTRACT.

O2 (generic signatures): no qualifying label (unchanged).

O3 explicitly leaves the comparator API contract unresolved ("It's unclear
whether SortMaps and SortSlices should take a less or compare function") ->
MISSING_API_CONTRACT -> QUALIFIES.

Corrected primary -> W2-O3.
```

## W4

```text
The helper is an alternative solution to the documentation requirement
("A OR B"), not an independent required obligation. Splitting into
W4-O1 + W4-O2 turned OR into AND and produced a vote from the helper.

Corrected:
  W4-O1 (make the base32 requirement explicit) is the authoritative
  obligation; it has no qualifying four-class gap.
  helper = alternative_solution_note (NOT an independent atomic
  obligation).
  W4 -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION.
```

## Revised qualifying workloads

```text
W1  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W2  -> primary W2-O3
W3  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W4  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W5  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION
W6  -> NON_CODEABLE_FOR_BOUNDARY_REPLICATION

qualifying workloads = 1/6 (W2 only)
```

## Consequence

```text
maximum possible classifiable workloads = 1 < 4
=> the frozen packet outcome function mathematically yields
   INSUFFICIENT_BOUNDARY_REPLICATION_EVIDENCE (to be applied mechanically
   in the later phase).
```

## Declarations

```text
no workload replacement
no post-hoc acquisition
original Phase B files NOT rewritten (kept as history)
W3 / W5 / W6 records unchanged (accepted)
```
