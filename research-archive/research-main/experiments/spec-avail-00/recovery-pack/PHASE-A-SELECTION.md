# SPEC-AVAIL-00 — Phase A Selection

> Applies frozen `WORKLOAD-SELECTION.md` S1–S6 to the 10-candidate neutral manifest.  
> No obligation extraction or Phase-C coding is performed here.

## Selection application

All 10 candidates satisfy the pool-level bounded-scope, pre-T0 pin, bundle-preservability, and deterministic-acceptance-existence requirements. Because more than six remained eligible, S4's **task completeness** criterion was applied using the allowed title field only.

For this Phase-A application, `HIGH` title-only completeness means the title itself names a concrete condition/operation **and** an observable incorrect/desired relation (or a precise representation target) without opening the task body. `MEDIUM/LOW` candidates remain valid pool members but are not selected when six `HIGH` candidates already satisfy domain distinctness. This is a selection-record judgment, not a semantic-obligation judgment and not a specification-richness measure.

## Selected six

| workload | candidate | title-derived domain | neutral S4 reason |
|---|---|---|---|
| W1 | C01 — `arran4/golang-ical#143` | calendar metadata / color representation | BOUNDED; acceptance material exists; temporal provenance pinned; title-only completeness HIGH |
| W2 | C03 — `go-yaml/yaml#1071` | serialization / multiline whitespace | BOUNDED; acceptance material exists; temporal provenance pinned; title-only completeness HIGH |
| W3 | C04 — `BurntSushi/toml#470` | configuration syntax / inline-collection validation | BOUNDED; acceptance material exists; temporal provenance pinned; title-only completeness HIGH |
| W4 | C06 — `validatorjs/validator.js#2863` | datetime validation / RFC3339 | BOUNDED; acceptance material exists; temporal provenance pinned; title-only completeness HIGH |
| W5 | C08 — `go-task/task#2972` | remote include / credential masking | BOUNDED; acceptance material exists; temporal provenance pinned; title-only completeness HIGH |
| W6 | C10 — `mattn/go-sqlite3#1447` | database statement cache / schema-change consistency | BOUNDED; acceptance material exists; temporal provenance pinned; title-only completeness HIGH |

Selected count: **6**.  
Distinct title-derived domains among selected: **6** (>=3).

## Non-selected eligible candidates

| candidate | title-derived domain | preserved rule-based reason |
|---|---|---|
| C02 — `dateutil/dateutil#1548` | calendar recurrence / ordinal weekday | S4 task-completeness tie-break: title names the requested feature but does not state an observable relation as explicitly as the six selected HIGH-completeness titles. |
| C05 — `go-playground/validator#1595` | identifier validation / UUID | S4 task-completeness tie-break: title requests UUID-v7 validation but does not expose a concrete acceptance/failure relation at title-only visibility. |
| C07 — `google/diff-match-patch#157` | text patching / line-break handling | S4 task-completeness tie-break: title identifies a line-break problem area but leaves the expected relation less explicit at title-only visibility. |
| C09 — `cli/go-gh#279` | terminal presentation / color scheme | S4 task-completeness tie-break: generic “Support for ColorScheme” title is the least complete task identity under the permitted manifest view. |

## Independence / contamination boundary

- Each selected workload is a distinct public task identity in a distinct repository/base program.
- Selection did not use anticipated specification richness, anticipated checker failure, or desired packet outcome.
- Domain labels were derived from titles, not repository purpose or issue-body semantics.
- No selected bundle is unsealed in this phase.
