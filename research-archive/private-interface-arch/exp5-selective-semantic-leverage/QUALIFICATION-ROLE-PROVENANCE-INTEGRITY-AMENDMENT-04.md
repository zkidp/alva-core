# QUALIFICATION ROLE PROVENANCE INTEGRITY AMENDMENT 04

Status: DRAFT FOR PROTOCOL-OWNER REVIEW

Amendment to: `simulation/qualify_candidate.py` and
`simulation/test_qualify_candidate.py`.

## 1. Background (discovery evidence)

Normative qualification run 01
(`candidates/C001/NORMATIVE-QUALIFICATION-RUN-C001.json`, SHA-256
`aed8e94c...`) produced a program verdict of `UNQUALIFIED` solely on two
role-provenance gates:

```text
ROLE-AUTHOR_A: predecessor attestation SHA mismatch
ROLE-AUTHOR_B: artifact hash mismatch: CANDIDATE-ARTIFACT-MANIFEST.json
```

Both are confirmed implementation/interface defects, not C001 semantic
failures:

```text
ROLE-A  freeze binds 1f3fe52e... = SHA-256 of the canonical committed
        attestation bytes (Git blob); the qualifier hashed the Windows
        working-tree (CRLF) representation instead -> checkout representation
        defect.

ROLE-B  freeze binds the manifest externally via
        candidate_artifact_manifest.raw_content_sha256 = cf94c63b... and
        git_blob_object_id = 43b672ff... (blob identical at e2253cb and
        HEAD); the qualifier read a non-existent produced_artifact_hashes
        field -> frozen-schema interface defect.
```

Disposition:

```text
RUN01 = NON_BINDING_DIAGNOSTIC
qualification_effect = NONE
C001 disposition = UNDECIDED
```

## 2. Defect A fix — canonical attestation provenance

Role-attestation provenance reads the Git canonical committed bytes:

```text
HEAD:<attestation_path>
  -> git blob bytes
  -> SHA-256
  -> compare stage_freeze.predecessor_attestation_sha256
```

LF committed bytes are the normative identity; the Windows CRLF checkout
representation does not affect provenance. This is NOT CRLF-normalize-and-
accept: the checker reads the Git canonical object directly and fails closed
if the path is unresolvable at HEAD. A committed attestation that actually
changed fails closed.

## 3. Defect B fix — AUTHOR_B real manifest binding

AUTHOR_B no longer uses `produced_artifact_hashes`. It requires the real
frozen external binding and verifies:

```text
stage_freeze.candidate_artifact_manifest.path
    == "CANDIDATE-ARTIFACT-MANIFEST.json"

actual candidate manifest raw SHA
    == candidate_artifact_manifest.raw_content_sha256

artifact_commit:<path> git blob
    == candidate_artifact_manifest.git_blob_object_id

HEAD:<path> git blob
    == candidate_artifact_manifest.git_blob_object_id

producing_role_identity
    == B-003 attestation execution_identity

canonical B attestation SHA
    == predecessor_attestation_sha256
```

No fallback: if `candidate_artifact_manifest` is missing, FAIL CLOSED
(re-introducing the synthetic `produced_artifact_hashes` interface is
forbidden).

## 4. Scope

```text
A. role attestation uses Git canonical committed bytes for predecessor binding
B. AUTHOR_A continues to use produced_artifact_hashes
C. AUTHOR_B uses the real candidate_artifact_manifest external binding
D. corresponding regression tests
E. normative qualifier plumbing
```

Unchanged:

```text
A/B/C identities                     UNCHANGED
A/B stage freezes                    UNCHANGED (bytes untouched)
C001 artifacts                       UNCHANGED
Reviewer-C G1-G8                     UNCHANGED
G1-G8 meanings                       UNCHANGED
I1-I8 meanings/implementation        UNCHANGED (mechanical_i1_i8() untouched)
Amendment 02 / Amendment 03          UNCHANGED / CLOSED
seed / selection / model             NOT AUTHORIZED
```

## 5. Required regression tests

```text
ROLE-A
  canonical committed attestation bytes PASS
  CRLF working-tree representation does not change canonical provenance
  committed/canonical attestation SHA mismatch FAIL
  identity mismatch FAIL
  slot-range mismatch FAIL
  TASK-STATEMENT produced hash mismatch FAIL

ROLE-B
  real C001 B-stage freeze PASS
  cf94c63b raw manifest binding PASS
  e2253cb blob = 43b672ff PASS
  HEAD blob = 43b672ff PASS
  wrong raw SHA FAIL
  wrong artifact_commit blob FAIL
  HEAD manifest drift FAIL
  missing candidate_artifact_manifest binding FAIL
  identity / predecessor attestation mismatch FAIL

Regression
  full existing suite continues PASS
```

## 6. Post-implementation execution order

```text
Amendment 04 implementation
  -> regression suite PASS
  -> real C001 ROLE-A / ROLE-B provenance preflight PASS
  -> protocol-owner review of implementation SHA
  -> single-file Amendment 04 freeze record
  -> protocol-owner review of freeze SHA
  -> normative qualify_candidate.py fresh rerun
  -> program-produced QUALIFIED / UNQUALIFIED
  -> STOP
```

The already-frozen post-freeze I1-I8 8/8 packet is NOT rerun by this
amendment (role-provenance-only; the normative rerun itself re-executes
G1-G8 + I1-I8 after role gates pass).
