# NORMATIVE-BOUNDARY-ELIGIBILITY-00 — Phase A Candidate Manifest (Revised)

> Status: CAPTURED (corrected scanner re-execution) — 24 eligible; domain-quota selection performed.
> Acquisition by corrected `tools/acquire_pool_phase_a.py` (frozen total function: FIRST issue surviving ALL screens).
> Original 13e6a63 manifest retained as history.

## NO_CANDIDATE sources

| source | domain | reason |
|---|---|---|
| `square/go-jose` | security/privacy | no issue survives all frozen screens |
| `mileusna/ical` | date-time | repository not found (404) |
| `zoumo/goset` | data-structure/algorithm | no issue survives all frozen screens |

## Eligible pool (source order)

| ID | source (order) | domain | title (metadata only) | created | base commit | captured |
|---|---|---|---|---|---|---|
| C01 | `tidwall/pretty` (1) | serialization/parsing | Feature Request: python style json string | 2025-07-27T14:06:59Z | `9090695766b652478676cc3e55bc3187056b1ff0` | 2026-08-23T20:20:24Z |
| C02 | `mailru/easyjson` (2) | serialization/parsing | code generator pretends to allow use of embedded structs with cu | 2020-07-10T18:11:48Z | `8ba3c7bdceed0f2e8089b8bac6627e18a1392659` | 2026-08-23T20:20:25Z |
| C03 | `json-iterator/go` (3) | serialization/parsing | jsoniter.Unmarshal incorrectly sets pre-initialized map[string]a | 2025-11-27T03:10:40Z | `71ac16282d122fdd1e3a6d3e7f79b79b4cc3b50e` | 2026-08-23T20:20:27Z |
| C04 | `xeipuuv/gojsonschema` (4) | validation | gojsonschema.Compile() is not thread safe | 2020-04-02T17:04:41Z | `b537c054d4b486d62f64a76b8d48fdf38a0ea99d` | 2026-08-23T20:20:28Z |
| C05 | `santhosh-tekuri/jsonschema` (5) | validation | santhosh-tekuri jsonschema converts oversized JSON numbers to un | 2026-07-10T20:55:48Z | `b0fc661f4939578bc429f408c18202573dbafcc4` | 2026-08-23T20:20:29Z |
| C06 | `ajv-validator/ajv` (6) | validation | deepPatternProperties & deepPatternRequired & uniquePatternPrope | 2026-07-16T06:53:56Z | `f177fe323420ccb23e1a79445fd470cbf80aee7c` | 2026-08-23T20:20:31Z |
| C07 | `caddyserver/certmagic` (8) | security/privacy | Add more standardized error definitions | 2026-01-12T17:34:35Z | `d2a72863e63a7f37fc4bb39859614807d550b9df` | 2026-08-23T20:20:32Z |
| C08 | `golang/oauth2` (9) | security/privacy | oauth2: NewClient forwards bearer token on cross-host redirects | 2026-05-06T16:50:55Z | `4d954e69a88d9e1ccb8439f8d5b6cbef230c4ef9` | 2026-08-23T20:20:33Z |
| C09 | `araddon/dateparse` (10) | date-time | Missing time format - "01-02-2006 15:04:05" | 2025-08-12T15:42:53Z | `6b43995a97dee4b2c7fc0bdff8e124da9f31a57e` | 2026-08-23T20:20:35Z |
| C10 | `adhocore/gronx` (11) | date-time | Environment variable references in tasker file | 2026-02-03T18:50:40Z | `22f96d868d5ac589058ab8569b13f167f8c45228` | 2026-08-23T20:20:36Z |
| C11 | `workiva/go-datastructures` (13) | data-structure/algorithm | Google | 2026-01-05T20:02:58Z | `89d15facb2e3d7ae0c819fa43b66a2153e77196f` | 2026-08-23T20:20:37Z |
| C12 | `smallnest/queue` (14) | data-structure/algorithm | Feature Request: Len() on CQueue | 2023-02-06T16:48:52Z | `f5783f63592f8bc7b3a612dba6fc51eac1a16f89` | 2026-08-23T20:20:38Z |
| C13 | `goreleaser/goreleaser` (16) | build/tooling | ci: Windows tests fail permanently once the shared setup-zig cac | 2026-08-08T18:37:35Z | `54a6c8e941da2236e1704e23d8481ca3311fc726` | 2026-08-23T20:20:39Z |
| C14 | `google/wire` (17) | build/tooling | Consider a mechanism to permit automatically binding a type to i | 2020-03-14T19:18:08Z | `fda113507a5479ee9f8afc6a4b6101244ebc7c0f` | 2026-08-23T20:20:41Z |
| C15 | `mgechev/revive` (18) | build/tooling | var-naming: initialismsAsWords option | 2026-05-19T17:45:51Z | `339f90dc34f547f217ca5abb6333057e6c154954` | 2026-08-23T20:20:42Z |
| C16 | `alexflint/go-arg` (19) | configuration | Don't force -h to help | 2026-03-16T21:00:26Z | `bd684bc5f43fa23006993c86c68ccfb881a8beb3` | 2026-08-23T20:20:44Z |
| C17 | `kelseyhightower/envconfig` (20) | configuration | Support for separating the names of nested structs with a double | 2025-08-04T13:50:29Z | `7834011875d613aec60c606b52c2b0fe8949fe91` | 2026-08-23T20:20:45Z |
| C18 | `ilyakaznacheev/cleanenv` (21) | configuration | Custom functions are not running for values from files | 2021-05-23T16:31:40Z | `336db15d5dc07661f0da62a037f7fe6057585803` | 2026-08-23T20:20:46Z |
| C19 | `valyala/fasthttp` (22) | API/error semantics | Client: add DoContext method for context.Context-aware request e | 2026-05-01T15:28:15Z | `5b5c1be52ca382dcea0ed86931b3f1d2aba9dce6` | 2026-08-23T20:20:48Z |
| C20 | `go-kit/kit` (23) | API/error semantics | Potential issue with Counter internal slice management | 2024-07-19T01:57:59Z | `78fbbceece7bbcf073bee814a7772f4397ea756c` | 2026-08-23T20:20:49Z |
| C21 | `labstack/echo` (24) | API/error semantics | Unclear behaviour of `*` in routes | 2024-04-05T11:10:04Z | `447c92d842e2f91c07eb032f619bea212beeee60` | 2026-08-23T20:20:50Z |
| C22 | `uber-go/zap` (25) | other | exp: zapslog / replaceattr support | 2024-11-12T11:56:50Z | `0ba452dbe15478739ad4bab1067706018a3062c6` | 2026-08-23T20:20:52Z |
| C23 | `golang/groupcache` (26) | other | Support whether the returned value was cached or not | 2016-01-20T19:22:52Z | `604ed5785183e59ae2789449d89e73f3a2a77987` | 2026-08-23T20:20:53Z |
| C24 | `etcd-io/bbolt` (27) | other | `Tx.Check` can hang or dereference invalid pages when branch ref | 2026-08-14T20:47:11Z | `0464afc4b2120d472bae971ac2934f947145418e` | 2026-08-23T20:20:55Z |

