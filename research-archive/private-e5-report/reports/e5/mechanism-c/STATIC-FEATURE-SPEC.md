# E5 Static Semantic-Leverage Feature Specification

**Record:** `E5_STATIC_FEATURE_SPEC_01`

**Label:** POST-CONFIRMATORY / HYPOTHESIS-GENERATING. The semantic-radius hypothesis is **not** preregistered and is explicitly outcome-dependent in origin. What is frozen here is the *feature set*, not a score or a hypothesis test.

**Outcome-blind extraction rule:** the extractor reads only:

1. the frozen 168-task membership (admission freeze),
2. per-candidate operative binding metadata (session manifest: statement / reference paths),
3. the authoritative task statement and obligation set,
4. the fixture workspace,
5. the operative canonical TEXT reference,
6. the operative affordance application record (and, for edit-locality only, the affordance source tree).

It does **not** read the result index, verifier outcomes, adoption records, transcripts, token usage, or any other session outcome. Feature definitions below are fixed before the outcome join.

## A. Semantic radius / structural spread

Computed from fixture vs operative TEXT reference source diff on the task module(s):

- `changed_defs` — fn/type definitions whose raw text differs
- `changed_old_names`, `changed_new_names` — renamed identifiers
- `refs_changed_entity` — token references in the fixture to changed identifiers
- `call_sites_changed_entity` — `(call <changed-fn> ...)` occurrences in the fixture
- `affected_files`, `affected_modules` — task-module files/modules with a non-empty diff (single-module pool; cross-module depth cannot vary and is reported as 0/constant)
- `direct_caller_fns` — fixture functions calling a changed function
- `indirect_caller_fns` — functions calling a direct caller (closure)
- `max_propagation_depth` — longest caller-closure level above changed functions
- `reference_diff_lines` — +/- lines between fixture and reference
- `changed_source_lines` — count of changed lines (reference side)
- `semantic_sites_changed` — changed definitions + changed call sites
- `changed_line_span` — distance between first and last changed reference line (edit locality)

## B. Semantic coupling

Binary/ordinal flags (computed from the same diff):

- `symbol_binding_changed` — identifier renamed
- `signature_changed` — params or returns changed on a function
- `parameter_list_changed` — params differ
- `type_relation_changed` — type form changed
- `effect_changed` — `(eff ...)` annotation changed
- `constructor_state_entry_changed` — constructor fn (name prefix `new_`/`make_`/`create_`) changed
- `caller_behavior_changed` — call sites changed
- `api_contract_changed` — `(export ...)` line changed
- `multiple_categories` — >=2 coupling flags set

## C. Obligation burden

From the frozen obligation set:

- `obligations_total`, `obligations_load_bearing`
- `obligations_preservation` — spans matching preserve/do-not-change/unchanged wording
- `obligations_state_transition` — spans describing a target transition/result
- `obligations_state_entry` — spans describing state-entry/constructor change
- `obligations_other` — remaining spans

Text classification is a mechanical approximation; the exact span text is retained in the extractor output for review.

## D. Affordance coverage

From the operative affordance application record (applicable tasks only):

- `aff_family` — designated semantic family (`set_effect` / `rename_entity` / `migrate_signature`; `none` for neutral)
- `aff_served_obligations` — obligation ids the application record claims to serve
- `affordance_coverage_fraction` — served obligations / load-bearing obligations
- `affordance_complete` — served set covers all load-bearing obligations
- `obligations_requiring_extra_text` — load-bearing obligations not served by the affordance

No verifier outcome is used to decide coverage.

## E. Reference edit locality

From the reference diff:

- `files_changed_by_ref`, `semantic_sites_changed`, `total_diff_lines`, `changed_line_span`
- `one_intent_multiple_edits` — one statement-level intent maps to >1 textual edit site (changed defs + changed call sites > 1)

## Non-goals

- No composite `SEMANTIC-RADIUS-SCORE` is defined here.
- No arbitrary weighting is introduced.
- Cross-module propagation depth is not invented: the E5 fixture pool has exactly one non-app module per candidate.

## Freeze

SHA-256 of this specification, of `static_feature_extractor.py`, and of `E5-STATIC-TASK-FEATURES.csv` are recorded in `STATIC-FEATURE-FREEZE.json`, together with the no-outcome-read declaration.
