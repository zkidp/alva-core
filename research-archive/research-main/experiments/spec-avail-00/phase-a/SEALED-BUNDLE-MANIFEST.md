# SPEC-AVAIL-00 — Sealed-Bundle Manifest

> Records the byte-level sealed capture status of the six selected bundles
> as required by frozen R7/S6. Status: **NO BYTE-LEVEL CAPTURE EXISTS** for
> any selected bundle at the time of Phase-A freeze. See
> `PHASE-A-BUNDLE-HASH-ERRATUM.md`.

| workload | candidate | capture identity | captured_at | base_commit | bundle_sha256 | member hashes | sealed |
|---|---|---|---|---|---|---|---|
| W1 | C01 — `arran4/golang-ical#143` | issue metadata only (number/title/created_at) | not captured | `f817e14cadc282fc6438eba1c3dc2385a3ec5c03` | NOT_CAPTURED | NONE | NO (identity pin only) |
| W2 | C03 — `go-yaml/yaml#1071` | issue metadata only | not captured | `f6f7691b1fdeb513f56608cd2c32c51f8194bf51` | NOT_CAPTURED | NONE | NO (identity pin only) |
| W3 | C04 — `BurntSushi/toml#470` | issue metadata only | not captured | `b66ba2a06c25e1fd378bc5c883f131bbe61fb41e` | NOT_CAPTURED | NONE | NO (identity pin only) |
| W4 | C06 — `validatorjs/validator.js#2863` | issue metadata only | not captured | `a79ff980ab14257e795332989e497bdff3218e87` | NOT_CAPTURED | NONE | NO (identity pin only) |
| W5 | C08 — `go-task/task#2972` | issue metadata only | not captured | `37898d9102f8b97fa898bc7ff8a3c4dd2d06e61d` | NOT_CAPTURED | NONE | NO (identity pin only) |
| W6 | C10 — `mattn/go-sqlite3#1447` | issue metadata only | not captured | `e27b5e9fc34ea20ee959fe5757ccd7c19a464e40` | NOT_CAPTURED | NONE | NO (identity pin only) |

## Meaning

```text
The Phase-A records pin each selected identity (repo, issue, title, creation
timestamp, base commit) and a neutral descriptor hash. They do NOT bind the
bytes of the actual task bundle (issue/task-brief snapshot + repo snapshot),
and no such byte capture exists on the local machine.

A bundle marked sealed=YES would have been required to hash-bind the exact
semantic bytes before Phase B. None of the six bundles qualifies.
```
