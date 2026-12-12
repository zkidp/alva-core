# Qualification candidate-package interface amendment 02

> Date: 2026-09-01
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW**
> Trigger: C001 pilot exposed a frozen `qualify_candidate.py` interface
> mismatch against the real directory-based Author-B package
> (commit `e2253cb`).
> Scientific design unchanged: G1-G8 / I1-I8 meanings, I4 threshold,
> I5 leakage rules, I6 repeat count = 3, I8 two actual wrong variants,
> binary identity, verifier predicates, C001 statement and semantic
> outcome all unchanged.

## 1. Problem

The frozen `simulation/qualify_candidate.py` was written against the early
synthetic flat-file fixture:

```text
fixture.txt
reference.txt
verifier-manifest.json
verifier
wrong-variant-1/
wrong-variant-2/
```

and requires the seven root-level manifest fields:

```text
candidate_id
verifier_command
authored_artifacts
required_files
artifact_hashes
wrong_variant_dirs
wrong_variant_tree_hashes
```

The real Author-B construction (per the frozen experiment design) produces a
directory/workspace package:

```text
fixture/
references/text/
references/affordance/
verifier/verify_workspace.py
wrong-variants/<variant>/
evidence/
CANDIDATE-ARTIFACT-MANIFEST.json
verifier-predicate-manifest.json
```

The committed manifest (`e2253cb`) uses `artifact_inventory`,
`tree_hashes`, `reference_workspaces`, `wrong_variants`, `evidence_files`,
`verifier`, `stage_freeze_note` — not the seven flat fields. The harness also
hardcodes `fixture.txt` (I3) and the verifier invocation contract differs.

## 2. Scope

This amendment changes ONLY the qualification harness loader/interface so it
can mechanically read the real directory-based package. It does NOT change
any gate's scientific meaning and does NOT change C001 artifacts.

## 3. Interface mapping (frozen for amendment 02)

### 3.1 Manifest field derivation

The loader derives the frozen seven-field contract from the real manifest
instead of requiring those fields verbatim:

```text
candidate_id              <- manifest.candidate_id (required)
verifier_command          <- manifest.verifier.command_template with
                             <candidate_root> and <workspace_directory>
                             substituted (required)
authored_artifacts        <- union of manifest.artifact_inventory[].path and
                             manifest.evidence_files[] (required non-empty)
required_files            <- manifest.artifact_inventory[].path (required
                             non-empty)
artifact_hashes           <- manifest.artifact_inventory -> {path: sha256}
                             (required, must cover required_files exactly)
wrong_variant_dirs        <- manifest.wrong_variants[].path (required,
                             exactly 2)
wrong_variant_tree_hashes <- manifest.wrong_variants[] ->
                             {path: tree_sha256} (required, exactly 2)
```

Derivation is mechanical; missing/unknown fields fail closed with
`HOLD_E5_CANDIDATE_PACKAGE_INTERFACE`.

### 3.2 I3 fixture text

I3 uses the concatenation of all files under `fixture/` (sorted by relative
path) as the fixture text, instead of a hardcoded `fixture.txt`.

### 3.3 I6 determinism

The verifier command is the derived `verifier_command` with the workspace set
to the canonical TEXT reference directory (`references/text`). Repeat count
remains 3; identity rule remains
`SHA256(returncode + "\n" + stdout + "\n" + stderr)`.

### 3.4 I8 wrong variants

Each of the exactly two `wrong-variants/<variant>/` directories is a complete
standalone workspace. The checker runs the derived verifier command against
each variant directory directly (no overlay onto the candidate root). Tree
hash binding uses `wrong_variant_tree_hashes` derived from
`manifest.wrong_variants[].tree_sha256`. Both must FAIL.

## 4. Explicitly unchanged

```text
G1-G8 definitions and meanings      : UNCHANGED
I1-I8 scientific meanings           : UNCHANGED
I4 freshness threshold              : UNCHANGED (0.80 per-task bigram)
I5 leakage rules                    : UNCHANGED (frozen LEAKAGE_RULES)
I6 repeat count                     : UNCHANGED (3)
I8 wrong-variant count              : UNCHANGED (exactly 2 actual variants)
binary identity                    : UNCHANGED (eeb8d437... / 0.14.1-preview.2)
verifier predicates                : UNCHANGED
C001 statement / semantic outcome  : UNCHANGED
qualification threshold            : UNCHANGED
seed / selection / model experiment: UNCHANGED
```

## 5. Implementation

New loader module `simulation/qualify_loader_am02.py` provides:

```text
derive_binding(manifest)          -> seven-field contract
fixture_text(candidate_dir)       -> concatenated fixture/ text
canonical_text_workspace(manifest)-> references/text path
wrong_variant_workspaces(manifest)-> [wrong-variants/...] (exactly 2)
```

`qualify_candidate.py` is updated to use the loader for real packages while
keeping the same fail-closed semantics. No gate logic is rewritten.

## 6. Dry validation

Before any stage freeze, run the amended loader against the committed
`e2253cb` C001 package and require:

```text
derivation succeeds mechanically
I3 fixture text non-empty and identifiers present
I6 3 clean runs, identical identity
I8 both variant workspaces FAIL
no HOLD_E5_CANDIDATE_PACKAGE_INTERFACE
```

## 7. Stop boundaries

```text
amendment 02 drafting/implementation  : AUTHORIZED by this packet
C001 dry validation                   : REQUIRED before stage freeze
B manifest metadata change            : ONLY if dry validation requires it
AUTHOR-B stage freeze                 : AFTER dry validation PASS
Reviewer C                            : NOT STARTED
C002-C216                             : PAUSED
```
