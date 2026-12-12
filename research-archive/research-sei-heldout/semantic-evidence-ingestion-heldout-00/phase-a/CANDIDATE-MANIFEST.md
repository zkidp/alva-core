# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 — Phase A Candidate Manifest

> Status: CAPTURED — POOL OUT OF FROZEN BOUNDS (12 eligible; frozen bound 8-10).
> Acquisition executed by `tools/acquire_pool_phase_a.py` per frozen WORKLOAD-SELECTION.md (TOTAL FUNCTION).
> Metadata only; no issue body semantics used for selection.

## Eligible pool (source order)

| ID | source (order) | domain | title (metadata only) | created | base commit | acceptance | captured |
|---|---|---|---|---|---|---|---|
| C01 | `goccy/go-json` (1) | serialization/parsing | Implement omitnil json tag - 100€ bounty | 2023-02-26T09:50:20Z | `06ab2b4c8831e676ce45b84683aa735e173ba043` | YES | 2026-08-23T16:13:16Z |
| C02 | `PuerkitoBio/goquery` (2) | serialization/parsing | Function to find the selector of a node | 2017-08-09T03:36:10Z | `8806ada2a4ab225c06e9106f9631be80932db7ce` | YES | 2026-08-23T16:13:18Z |
| C03 | `asaskevich/govalidator` (3) | validation | IsURL does not accept domains with 3 consecutive hyphens | 2020-06-01T23:19:06Z | `21a406dcc535d9c8a8fcc1a3b7f51b2718c30065` | YES | 2026-08-23T16:13:19Z |
| C04 | `google/uuid` (4) | validation | transition to go1.27 std implementations of NewV4, NewV7 | 2026-07-14T18:51:44Z | `2d3c2a9cc518326daf99a383f07c4d3c44317e4d` | YES | 2026-08-23T16:13:20Z |
| C05 | `golang-jwt/jwt` (5) | security/privacy | Support for ML-DSA (FIPS-204) post-quantum signing algorithm | 2026-05-07T17:25:25Z | `1d7bc3f78241edd5844e034eea0a25e4b42b5f95` | YES | 2026-08-23T16:13:22Z |
| C06 | `robfig/cron` (6) | date-time | Day of the week enhancement | 2018-10-26T15:25:39Z | `b41be1df696709bb6395fe435af20370037c0b4c` | YES | 2026-08-23T16:13:23Z |
| C07 | `emirpasic/gods` (7) | data-structure/algorithm | Wrong benchmark function name in linkedhashmap | 2026-06-26T09:06:49Z | `1d83d5ae39fbb0de45a60365791ff1c8b9bae953` | YES | 2026-08-23T16:13:24Z |
| C08 | `golang-migrate/migrate` (8) | build/tooling | Postgres Drop() implementation incomplete | 2021-09-24T09:13:23Z | `10a92d0cc81953b21fae28c9becd4d594dcef868` | YES | 2026-08-23T16:13:26Z |
| C09 | `spf13/viper` (9) | configuration | Move watcher initilization in Watch Config out of goroutine and panic on failure | 2025-11-21T20:06:10Z | `528f7416c4b56a4948673984b190bf8713f0c3c4` | YES | 2026-08-23T16:13:27Z |
| C10 | `spf13/cobra` (10) | build/tooling | Arguments not passed to the help function  | 2024-06-08T18:11:48Z | `e94f6d0dd9a5e5738dca6bce03c4b1207ffbc0ec` | YES | 2026-08-23T16:13:29Z |
| C11 | `go-resty/resty` (11) | API/error semantics | Debug log doesn't Print full Headers when use otelhttp.DefaultClient | 2026-08-04T10:35:25Z | `503cee173b035791478d5c1f647f4202535591d0` | YES | 2026-08-23T16:13:30Z |
| C12 | `sirupsen/logrus` (12) | other | error in one Hook.Fire() prevents subsequent hooks from firing | 2016-08-31T21:41:20Z | `e5b6713580618875560ec106fc60a2ac82e14c96` | YES | 2026-08-23T16:13:31Z |

## Pool-size fact

```text
frozen pool bound : 8-10 eligible
actual eligible    : 12 (all 12 sources yielded a candidate)
selection         : NOT performed (frozen rule: STOP with HOLD; no discretionary adjustment)
```
