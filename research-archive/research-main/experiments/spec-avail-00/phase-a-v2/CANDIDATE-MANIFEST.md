# SPEC-AVAIL-00 — Phase A v2 Candidate Manifest

> Status: CAPTURED / SELECTION PENDING (selection indeterminate under frozen rules).
> Frozen protocol: `b494d24` (recovered bytes verified against git object on `codex/spec-avail-00`).
> Collector (verified recovery-pack): `build_candidate_pool.py` SHA-256 `99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3`.
> Enumeration executed prospectively by `tools/capture_pool_v2.py` on 2026-08-23 (capture window below).

## A1. Pool construction (prospective v2)

The frozen source enumeration (12 public repositories, same order as the verified collector) was re-run prospectively. Two changes vs v1 are recorded, not repaired: several v1 open issues have since closed, and `scylladb/go-set` now exposes an open question-form issue (#18).

| source | v2 screen result | neutral reason |
|---|---|---|
| `go-co-op/gocron` | OUT | no open issue available to form a task identity (title screen) |
| 11 other sources | eligible by mechanical collector screen | bounded/title screen passed |

## A2. Eligible candidates (capture-visible metadata only)

`tests/acceptance = YES` is the filename-inventory eligibility fact; no test contents are inspected. `base commit` is the last commit strictly before issue creation (pre-T0 pin). All 11 eligible candidates were byte-captured BEFORE any selection (see CAPTURE-MANIFEST.md).

| ID | repository / issue | title (title-only) | title-derived domain | created | pre-T0 base commit | tests | scope | S4 completeness |
|---|---|---|---|---|---|---|---|---|
| C01 | `arran4/golang-ical#26` | [feature] jCal support (rfc 7265) | calendar serialization / jCal RFC 7265 | 2021-01-31T03:33:04Z | `c451667b5431` | YES | BOUNDED | HIGH |
| C02 | `dateutil/dateutil#1472` | Issue with Python 3.15 alpha 7 and build of docs | build compatibility / Python 3.15 docs build | 2026-03-23T12:52:25Z | `c981f9c7aa91` | YES | BOUNDED | MEDIUM |
| C03 | `go-yaml/yaml#1071` | leading spaces in multiline string: marshal/unmarshal fails | serialization / multiline whitespace | 2025-03-15T11:51:14Z | `f6f7691b1fde` | YES | BOUNDED | HIGH |
| C04 | `BurntSushi/toml#451` | Re-definition of direct ancestor may pass undetected | configuration syntax / duplicate-key validation | 2025-08-24T11:57:55Z | `011fa2bc64ce` | YES | BOUNDED | HIGH |
| C05 | `go-playground/validator#1575` | [Bug]: `validateFn` does not propagage errors upwards | validation / error propagation | 2026-05-13T14:37:01Z | `7c334e52092a` | YES | BOUNDED | HIGH |
| C06 | `validatorjs/validator.js#2863` | `isRFC3339` accepts leap seconds at impossible instants | datetime validation / RFC3339 | 2026-08-23T00:39:05Z | `a79ff980ab14` | YES | BOUNDED | HIGH |
| C07 | `scylladb/go-set#18` | Possible to do zero allocation for this too? https://github.com/VictoriaMetrics/ | question-form / zero-allocation set (screen-sensitive) | 2021-07-21T06:31:11Z | `cc7b2070d91e` | YES | BOUNDED | LOW |
| C08 | `google/diff-match-patch#157` | patch_fromText and lines breaks issue in Python | text patching / line-break handling | 2024-04-09T06:09:34Z | `62f2e689f498` | YES | BOUNDED | MEDIUM |
| C09 | `go-task/task#2972` | Support masking credentials in remote include URLs | remote include / credential masking | 2026-08-13T09:03:26Z | `37898d9102f8` | YES | BOUNDED | HIGH |
| C10 | `cli/go-gh#191` | Add a test `term.Terminal` implementation for extension authors to use in tests | terminal testing / test utility | 2025-04-29T20:14:05Z | `61bf393cf4ae` | YES | BOUNDED | MEDIUM |
| C11 | `mattn/go-sqlite3#1447` | stmt cache (_stmt_cache_size) returns expired statements after schema changes (w | database statement cache / schema-change consistency | 2026-08-17T07:16:44Z | `e27b5e9fc34e` | YES | BOUNDED | HIGH |

## A3. Selection-visible boundary

This manifest contains task identity/title, title-derived domain, provenance/timestamps, artifact classes, acceptance-material existence, bounded-scope class, and S4 title-only completeness. It contains no semantic-obligation inventory, specification-richness score, checker capability result, detailed acceptance semantics, implementation inspection, or expected diagnostic class.

## A4. v1 → v2 delta (recorded, not repaired)

| v1 candidate | v2 status | note |
|---|---|---|
| C01 golang-ical#143 | replaced by golang-ical#26 | #143 no longer the newest open qualifying issue |
| C02 dateutil#1548 | replaced by dateutil#1472 | #1548 no longer open |
| C03 go-yaml#1071 | same | |
| C04 BurntSushi/toml#470 | replaced by BurntSushi/toml#451 | #470 no longer open |
| C05 validator#1595 | replaced by validator#1575 | #1595 no longer open |
| C06 validatorjs#2863 | same | |
| (none) | go-set#18 now eligible | v1 screen-out; open question-form title exists at v2 |
| C07 diff-match-patch#157 | same | |
| C08 go-task#2972 | same | |
| C09 cli/go-gh#279 | replaced by cli/go-gh#191 | #279 no longer open |
| C10 go-sqlite3#1447 | same | |

