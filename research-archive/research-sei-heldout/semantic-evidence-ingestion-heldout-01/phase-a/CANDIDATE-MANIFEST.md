# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase A Candidate Manifest

> Status: CAPTURED — 9 eligible (no upper bound); selection performed.
> Acquisition executed by `tools/acquire_pool_phase_a.py` per frozen WORKLOAD-SELECTION.md (TOTAL FUNCTION).
> Metadata only; no issue body semantics used for selection.

## Sources with NO_CANDIDATE

| source | reason |
|---|---|
| `sethvargo/go-password` | no issue survives all frozen screens |
| `golang-module/carbon` | no issue survives all frozen screens |
| `knadh/koanf` | no issue survives all frozen screens |

## Eligible pool (source order)

| ID | source (order) | domain | title (metadata only) | created | base commit | acceptance | captured |
|---|---|---|---|---|---|---|---|
| C01 | `tidwall/gjson` (1) | serialization/parsing | Result.Uint and Result.Int silently overflow on large numbers | 2026-08-10T10:23:07Z | `7d8b3821e9d2acf35e8a226b63fcf801078e9b96` | YES | 2026-08-23T16:34:57Z |
| C02 | `alecthomas/participle` (2) | serialization/parsing | Request for feature: partial parsing | 2021-10-16T22:19:41Z | `4b8df9628d3e6e8a923e8b93d62c0bb3dbce7fb5` | YES | 2026-08-23T16:34:59Z |
| C03 | `go-ozzo/ozzo-validation` (3) | validation | bug about type alias | 2022-09-01T11:28:37Z | `1edbac283e755c54032be5d9808afb5cf706b9d2` | YES | 2026-08-23T16:35:00Z |
| C04 | `gookit/validate` (4) | validation | Question：在使用struct方法验证一个struct A的时候，其中一个成员a是另一个struct B组成的slice，那如何设置a的tag来调用B | 2023-08-28T03:32:57Z | `64f1fe3e1ebcb2cd4de1d9c412a035af4cfce217` | YES | 2026-08-23T16:35:02Z |
| C05 | `gammazero/deque` (7) | data-structure/algorithm | avoid slice bound checks using unsafe | 2026-01-04T12:11:25Z | `5ab0fa65a6111d681f3e4d9af86bf47da7051b8a` | YES | 2026-08-23T16:35:03Z |
| C06 | `golangci/golangci-lint` (8) | build/tooling | staticcheck(SA4023): invalid memory address or nil pointer dereference | 2026-08-21T15:48:44Z | `f84535e9743220e244192f692b8c561ddf3a1c90` | YES | 2026-08-23T16:35:04Z |
| C07 | `spf13/pflag` (10) | configuration | Offer easy way to override FlagUsages' format string | 2015-11-15T22:42:32Z | `08b1a584251b5b62f458943640fc8ebd4d50aaa5` | YES | 2026-08-23T16:35:06Z |
| C08 | `gin-gonic/gin` (11) | API/error semantics | BindUnmarshaler should include the field name in error messages | 2025-07-14T15:00:49Z | `bdc1ad7987b6931801af9d50e2df25667fdfaaf4` | YES | 2026-08-23T16:35:07Z |
| C09 | `rs/zerolog` (12) | other | hlog.RemoteAddrHandler() not working when real-ip is set by chi middleware.Rea | 2019-11-11T06:58:21Z | `4502cc19423fa7d0c90fb11971656739e30e0287` | YES | 2026-08-23T16:35:09Z |

