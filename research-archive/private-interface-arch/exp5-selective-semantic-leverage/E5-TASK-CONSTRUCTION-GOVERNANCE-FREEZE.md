# E5 Task-Construction Governance Freeze

> Date: 2026-08-31
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW (FREEZE REVISION)**
> Supersedes interpretation errors in `E5-TASK-CONSTRUCTION-GOVERNANCE-DRAFT.md`
> (which remains as historical draft).
> Normative source: `E5-PREREGISTRATION-DRAFT.md` Sections 5-7.
> Final design: 120 applicable + 48 neutral = 168 formal tasks; 1008 sessions.

## 1. Purpose

This packet freezes how the 168 fresh E5 tasks are authored, qualified,
seed-selected, and (only where prereg permits) replaced — before any candidate
content exists. It restores the preregistered Author A / Author B / Reviewer C
information flow, the normative G1-G8 concordance gates, the secret-seed
formal-selection chronology, and the applicable coordination strata.

Formal candidate admission is NOT authorized by this document.

## 2. Final task slots and quotas (frozen)

### 2.1 Applicable strata (18): family x intent x coordination

```text
family / intent            low  middle  high  total
set_effect / single         7      7      6     20
set_effect / mixed          7      6      7     20
rename_entity / single      6      7      7     20
rename_entity / mixed       7      7      6     20
migrate_signature / single  7      6      7     20
migrate_signature / mixed   6      7      7     20
---------------------------------------------------
applicable total                                  120
```

This yields, as a consequence:

```text
each family        = 40
each family single = 20
each family mixed  = 20
applicable low     = 40
applicable middle  = 40
applicable high    = 40
```

### 2.2 Neutral strata (3): coordination level

```text
low     16
middle  16
high    16
total   48
```

### 2.3 Total

```text
formal tasks      = 168 (120 applicable + 48 neutral)
arms              = 2 (TEXT, HYBRID)
replicates/task-arm = 3
formal sessions   = 1008
```

The applicable coordination table is a governance-stage prospective freeze
decision made before any candidate content; it is not derived from the power
simulation.

## 3. Author A / Author B / Reviewer C (prereg §5)

### 3.1 Author A — Statement and obligations

Author A produces only:

```text
- the authoritative task statement (natural language; no E5 tool/affordance
  names, no tool-schema mimicry, no arm-specific routing)
- the authoritative obligation set
```

Author A's output is frozen before Author B starts.

### 3.2 Author B — Fixture and reference

Author B **reads the frozen statement and obligation set** and produces:

```text
- task fixture
- canonical TEXT reference
- where applicable, affordance-assisted reference
- verifier implementation / verifier-predicate manifest
```

Author B is blind to E4 trajectories, model results, and other candidates, but
is NOT blind to the normative statement/obligations: the verifier must be
provably checking only statement-authorized obligations.

### 3.3 Reviewer C — Concordance auditor

Reviewer C does not participate in Author A or Author B work and audits the
complete chain:

```text
authoritative statement
  -> obligation map
  -> fixture
  -> reference solution
  -> hidden verifier predicate
```

Reviewer C must be able to audit the verifier-predicate manifest to
obligation mapping (predicate-level concordance); whether C also sees verifier
source is decided by the GATE-CHECKER-SPEC, but predicate-level concordance
must always be auditable.

### 3.4 Information restrictions (prereg §5)

Authors A/B and Reviewer C must not use E4 trajectories, failed-run traces,
agent mistakes, or task-specific repair patterns as construction input. They
may use the public language specification, the semantics of the three
affordances, and aggregate E4 findings already reported in Paper 1.

### 3.5 Independence attestation

Attestations record actual execution identity and information boundaries:

```text
role
candidate-slot range
role execution / session / workspace identity
allowed-input manifest SHA
forbidden-input attestation
statement that no draft was shared with the other role before the
authoring-stage hash freeze
```

If roles are procedurally isolated rather than independently held, the
attestation must state this explicitly as **procedural isolation**, not as
independent blind review.

## 4. Candidate and reserve pools (prereg §7)

### 4.1 Candidate IDs and strata

Before any candidate content, 216 prospective candidate IDs are generated and
frozen, each bound to exactly one stratum and one domain:

```text
reserve_surplus(stratum) = max(2, ceil(0.25 x formal_quota(stratum)))

applicable strata (quota 6 or 7): surplus 2 per stratum (18 strata -> 36)
neutral strata (quota 16):        surplus 4 per stratum (3 strata -> 12)

candidate pool = 216 prospective candidates (all UNSELECTED before seed
reveal; formal target = 168, surplus target = 48, determined only by
secret-seed selection)
```

Candidate IDs are assigned before any content and must not encode quality
judgments. Tasks are never moved, copied, or swapped across candidate IDs
after authoring begins.

### 4.2 Domain manifest

`DOMAIN-POOL-MANIFEST.json` freezes the exact
`candidate_id -> stratum_id -> domain_class` mapping, with domain semantics
defined in `DOMAIN-CATALOG.json`. A domain cannot be swapped mid-construction
because a later slot is hard to fill.

## 5. Authoring-stage provenance (renamed)

The A/B simultaneous commit-reveal mechanism from the earlier draft is
retained only as **AUTHORING-STAGE-HASH-FREEZE** (provenance), and is
distinct from the prereg formal-selection secret-seed commit-reveal (§6).

## 6. Formal-selection secret-seed chronology (prereg §7)

The E5 commit-reveal is the preregistered secret-seed formal selection:

```text
freeze candidate IDs + stratum slots + secret-seed commitment
  -> author content into assigned slots
  -> freeze candidate bytes
  -> qualification
  -> freeze qualification decisions
  -> reveal and verify seed
  -> deterministic formal selection
```

### 6.1 Seed commitment

An independent protocol owner (not Author A/B/C) generates a 256-bit secret
seed from an OS cryptographic random source and freezes only:

```text
SHA256("E5-FORMAL-SELECTION-SEED-v1\n" + lowercase_seed_hex)
```

The seed stays confidential through authoring, candidate-byte freeze,
qualification, and qualification-decision freeze. Authors and Reviewer C must
not have access to the seed or formal ranking.

### 6.2 Reveal and deterministic selection

After candidate bytes and qualification decisions are frozen, the protocol
owner reveals the 64-character lowercase seed hex. Qualified candidates within
each stratum are ordered by ascending:

```text
SHA256("E5-FORMAL-SELECTION-v2\n" + lowercase_seed_hex + "\n" + candidate_id)
```

The first `quota(stratum)` qualified candidates form the formal set; the
remaining qualified candidates, in the same order, form that stratum's reserve
sequence. Hash ties are broken by ascending UTF-8 candidate ID.

### 6.3 Custody artifact

```text
seed_commitment
commitment_timestamp
protocol_owner_identity
candidate_bytes_freeze_sha
qualification_freeze_sha
seed_reveal
reveal_timestamp
commitment_verified = true
```

Timestamps and freeze hashes must establish commitment preceded all authoring
and reveal followed candidate-byte and qualification-decision freeze.

## 7. Normative concordance gates (prereg §6, unchanged)

Failure of any gate excludes the task before freeze.

```text
G1 Authoritative statement: exactly one natural-language normative statement
G2 Obligation map: every verifier predicate -> statement-authorized
   obligation; every load-bearing obligation -> reference evidence +
   verifier predicate; no verifier-only obligations
G3 Canonical reference PASS in a clean isolated workspace
G4 At least TWO semantically targeted wrong variants FAIL (a syntax error is
   not sufficient; each variant is a plausible omission/misinterpretation of
   a specific obligation)
G5 TEXT/semantic convergence for every applicable task (text-only reference
   and affordance-assisted reference converge to equivalent semantic target)
G6 Independent applicability audit (Reviewer C confirms designated
   affordance satisfies a load-bearing obligation; no post hoc family
   assignment)
G7 Evidence sufficiency (statement contains enough evidence for every
   load-bearing target-state obligation)
G8 Lexical non-cueing (no E5 tool/affordance names, no unnatural tool-schema
   paraphrase, no arm-specific routing; same statement bytes for TEXT/HYBRID)
```

## 8. Mechanical integrity gates (new, numbered I1-I8, not G)

The earlier draft's "G1-G8" renumbering is withdrawn. The mechanical checks
are retained under distinct labels:

```text
I1 statement bytes identical to frozen TASK-STATEMENTS.json entry
I2 exact slot match (candidate_id / stratum_id / domain_class)
I3 structural consistency (every load-bearing identifier in the statement
   must also appear in the fixture)
I4 freshness fingerprint (no prior-task structural clone)
I5 outcome/sensitivity leakage scan
I6 verifier determinism (repeated runs identical)
I7 artifact hash completeness
I8 the two actual G4 targeted wrong-variant workspaces must both FAIL (no
   string placeholders; complements G4's >=2 semantically targeted wrong
   variants)
```

## 9. Qualification failure vs replacement (prereg §7)

```text
qualification failure  -> candidate marked UNQUALIFIED
all qualification decisions frozen BEFORE seed reveal
seed reveal ranks only qualified candidates
first quota(stratum) qualified candidates = formal set
remaining qualified candidates = stratum reserve sequence

if any stratum has fewer qualified candidates than quota:
  HOLD_E5_FORMAL_STRATUM_QUOTA_UNSATISFIABLE
  (no borrowing across strata, no silent quota relaxation)
```

Reserve substitution is permitted only:

```text
before the first formal model call
for a documented post-selection qualification or integrity failure
by taking the next candidate in the affected stratum's frozen reserve order
```

After the first formal model call, no replacement is permitted; defects freeze
the raw result and require an amendment; repaired reruns are E5R sensitivity.

## 10. Statement schema (frozen)

```text
candidate_id
stratum_id
domain_class
authoritative_statement
obligation_set: [obligation_id, statement_span, load-bearing_designation]
```

## 11. Stop boundaries

```text
freeze-revision preparation   : AUTHORIZED (this packet)
candidate content authoring  : NOT AUTHORIZED
formal admission             : NOT AUTHORIZED
model calls                  : NOT AUTHORIZED
```
