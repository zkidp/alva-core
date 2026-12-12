# SPEC-AVAIL-00 — Phase A Candidate Manifest

> Status: PHASE A / SELECTION-VISIBLE METADATA ONLY.  
> Frozen protocol: `b494d24`; protocol freeze: `372e779a60cab7bdbcc9ad1f208fc1ef34425b28`.  
> Candidate-pool builder SHA-256: `99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3`.  
> The builder's declared boundary is metadata only; issue bodies / semantic contents are not used for selection.  
> **Domain labels below are assigned from issue titles only**, per the Phase-A execution instruction.

## A1. Pool construction

The source enumeration contained 12 public repositories. The bounded-scope/title screen produced **10 eligible candidates**, satisfying frozen S2 (8–10). Two source entries were screened out before the eligible pool:

| source | screen result | neutral reason |
|---|---|---|
| `go-co-op/gocron` | OUT | no open issue available to form a task identity |
| `scylladb/go-set` | OUT | available open titles failed the bounded/JUNK title screen (`cut ...?` / question-form title) |

Title-only screening also skipped broader/JUNK issues inside otherwise eligible repositories before taking the bounded task identity (for example TOML #494, go-yaml #1072, diff-match-patch #164). No issue-body semantics were used for those decisions.

## A2. Ten eligible candidates

`artifact types` deliberately records only selection-visible classes. `tests/acceptance = YES` is the filename-inventory eligibility fact; no test contents are inspected. `scope = BOUNDED` is the result of the title-only bounded-scope screen. `descriptor SHA-256` binds the neutral manifest identity and immutable repository base-commit pin; it is not a semantic-content hash.

| ID | repository / issue | title | title-derived semantic domain | created | pre-T0 base commit | artifact types | tests/acceptance | scope | title-only completeness | descriptor SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|
| C01 | `arran4/golang-ical#143` | [feature] Support color in hex representation (X-APPLE-CALENDAR-COLOR) | calendar metadata / color representation | 2026-05-22T15:25:41Z | `f817e14cadc282fc6438eba1c3dc2385a3ec5c03` (2026-05-16T12:59:10Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | HIGH | `474BE8219AC0399A7E1BA58D53AB3227E1935EC3278DE9451801971FA412791F` |
| C02 | `dateutil/dateutil#1548` | Feature request: nth ordinal weekday | calendar recurrence / ordinal weekday | 2026-08-10T00:51:55Z | `48bd1af97e71baf8e96fce5b663d589caac8f147` (2026-05-19T23:50:16Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | MEDIUM | `412AE9F4B2F91EED9D4BEB9C7661907948B4E3D492FB6825D03A1A094667E913` |
| C03 | `go-yaml/yaml#1071` | leading spaces in multiline string: marshal/unmarshal fails | serialization / multiline whitespace | 2025-03-15T11:51:14Z | `f6f7691b1fdeb513f56608cd2c32c51f8194bf51` (2022-05-27T08:35:30Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | HIGH | `031D339BF04CC62F3F589A93A554D52B9F9381EB41F082EAF2C43418DB4D20F4` |
| C04 | `BurntSushi/toml#470` | Adding keys to inline arrays and tables is incorrectly permitted | configuration syntax / inline-collection validation | 2026-04-22T03:42:38Z | `b66ba2a06c25e1fd378bc5c883f131bbe61fb41e` (2026-04-15T16:29:29Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | HIGH | `27642B9611F7ADED5AE0F2B8FE6AC0C0A08BA90A2B68C891D146012BF4D3EBE0` |
| C05 | `go-playground/validator#1595` | 功能请求 是否可以添加 uuid v7 的验证 | identifier validation / UUID | 2026-07-05T03:35:12Z | `695fbd0040e52dddc5d1603e46c561faea50a04f` (2026-07-03T21:35:52Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | MEDIUM | `FC765E98BC851AFFCCEB659D02EB6DD310A01EAC8A56A82237D7948F66D7FB07` |
| C06 | `validatorjs/validator.js#2863` | `isRFC3339` accepts leap seconds at impossible instants | datetime validation / RFC3339 | 2026-08-23T00:39:05Z | `a79ff980ab14257e795332989e497bdff3218e87` (2026-08-15T19:20:15Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | HIGH | `4306B599992E8EF54625D64B30A12602611F19DBE68E22E48AB0E4DD62A543D0` |
| C07 | `google/diff-match-patch#157` | patch_fromText and lines breaks issue in Python | text patching / line-break handling | 2024-04-09T06:09:34Z | `62f2e689f498f9c92dbc588c58750addec9b1654` (2019-07-25T21:06:14Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | MEDIUM | `63D6AE30D197F817B072818F1A14C740D89A584D54615BB0CCE0171D42996F87` |
| C08 | `go-task/task#2972` | Support masking credentials in remote include URLs | remote include / credential masking | 2026-08-13T09:03:26Z | `37898d9102f8b97fa898bc7ff8a3c4dd2d06e61d` (2026-08-11T20:09:25Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | HIGH | `C9489101B4B9266B34625803673FAB313C43A8CADA6198BD37808CF9AAE03B4F` |
| C09 | `cli/go-gh#279` | Support for ColorScheme | terminal presentation / color scheme | 2026-08-11T05:36:25Z | `97aa8a15e35f5dd5989933f60e7e00050f3f43de` (2026-08-05T23:47:30Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | LOW | `C5E53C2EF957BF6A2840657014845B08522308EC56E7B04F2012BC3DCFE39D2F` |
| C10 | `mattn/go-sqlite3#1447` | stmt cache (_stmt_cache_size) returns expired statements after schema changes (wrong results) | database statement cache / schema-change consistency | 2026-08-17T07:16:44Z | `e27b5e9fc34ea20ee959fe5757ccd7c19a464e40` (2026-08-17T07:15:21Z) | issue metadata; pinned repo tree; tests/acceptance filenames | YES | BOUNDED | HIGH | `C09B0556E72F3C1D81AD2D30EB4A557032769612B9418AC258A03343D93CF697` |

## A3. Visibility-boundary declaration

The manifest contains only task identity/title, title-derived domain, provenance/timestamps, artifact classes, acceptance-material existence, bounded scope/task-completeness metadata, and immutable base-commit identity. It contains **no** semantic-obligation inventory, specification-richness score, checker capability result, detailed acceptance semantics, implementation inspection, or expected diagnostic class.

The repository-static domain labels embedded in the supplied metadata collector are **not** used here; the Phase-A instruction for this run assigns domain labels from the candidate titles only. The collector's neutral repository order and metadata extraction remain provenance, not semantic evidence.
