# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Dataset A Source Identity Audit

```text
status : PASS_BOUNDED_IDENTITY_NOVELTY_WITH_1_UNRESOLVED_PRIOR_SOURCE_TOKEN
date   : 2026-08-24
scope  : GitHub repository metadata only
```

## Authorization boundary

```text
repository metadata      : AUTHORIZED AND USED
issue enumeration        : NOT AUTHORIZED; NOT PERFORMED
issue semantics          : NOT AUTHORIZED; NOT PERFORMED
gold adjudication        : NOT AUTHORIZED; NOT PERFORMED
Dataset B acquisition    : NOT AUTHORIZED; NOT PERFORMED
model runs               : NOT AUTHORIZED; NOT PERFORMED
```

## Frozen source-identity rule

```text
SOURCE_IDENTITY := github_repository_id + canonical_full_name_at_freeze

github_repository_id is the authoritative identity.
canonical_full_name_at_freeze is descriptive metadata.
proposed_slug is retained as input_alias / historical_slug.

A later rename that preserves github_repository_id does not change the
frozen source identity. Repository deletion or inaccessibility at Dataset A
acquisition remains governed by the existing SOURCE_UNAVAILABLE /
NO_CANDIDATE and acquisition-failure rules.

If multiple proposed slugs resolve to the same github_repository_id,
the protocol universe is invalid -> HOLD.
```

## Protocol-owner ruling

```text
PROTOCOL_OWNER_RULING_DATASET_A_UNRESOLVED_PRIOR_SOURCE_TOKEN_00

A frozen source-universe token that failed repository resolution at its
historical acquisition point, produced no candidate workload, produced no
repository/issue byte capture, and has no authoritative GitHub repository ID
in frozen evidence is classified as UNRESOLVED_PRIOR_SOURCE_TOKEN, not as
PRIOR_REPOSITORY_IDENTITY.

PRIOR_REPOSITORY_IDENTITIES       = 74 authoritative GitHub repository IDs
UNRESOLVED_PRIOR_SOURCE_TOKENS    = { mileusna/ical }
PROPOSED_REPOSITORY_IDENTITIES    = 108 authoritative GitHub repository IDs
```

## Mechanical result

```text
proposed slugs                         : 108
resolved proposed repository IDs       : 108
unresolved proposed slugs               : EMPTY
unique proposed repository IDs         : 108
recorded prior source tokens            : 75
PRIOR_REPOSITORY_IDENTITIES             : 74
UNRESOLVED_PRIOR_SOURCE_TOKENS          : ['mileusna/ical']
proposed duplicate repository IDs      : EMPTY
proposed IDs intersect prior identities : EMPTY
canonical-name intersection             : EMPTY
unresolved-token proposed-slug conflicts: EMPTY
unresolved-token canonical conflicts    : EMPTY
unresolved-token exact-name guard       : PASS
redirected proposed aliases             : 8
redirected prior aliases                : 0
case-normalized proposed slugs           : 0
case-normalized prior slugs              : 1
result                                  : PASS_BOUNDED_IDENTITY_NOVELTY_WITH_1_UNRESOLVED_PRIOR_SOURCE_TOKEN
```

## Bounded novelty claim

> The 108 proposed repositories have 108 unique GitHub repository IDs, with
> no intersection against all 74 prior repository identities recoverable from
> frozen evidence. One historical frozen source token, `mileusna/ical`, never
> resolved to a repository during its prior acquisition and has no recoverable
> authoritative repository ID; it is therefore retained separately as an
> unresolved prior source token rather than silently assigned or inferred an
> identity. No repository-identity disjointness claim is made for that
> unresolved token.

```text
No claim is made about the hypothetical historical GitHub identity, if any,
of mileusna/ical. No identity is inferred from names, search results, or
supporting material.

The unresolved-token exact-name guard prevents explicit token reuse only. It
is not repository-identity evidence and is not used as a novelty substitute.
```

## Redirected proposed aliases

| Proposed slug | Repository ID | Canonical full name |
|---|---:|---|
| `google/cel-go` | 124602093 | `cel-expr/cel-go` |
| `sdispater/pendulum` | 62095504 | `python-pendulum/pendulum` |
| `willf/bloom` | 1780633 | `bits-and-blooms/bloom` |
| `willf/bitset` | 1731413 | `bits-and-blooms/bitset` |
| `codahale/hdrhistogram` | 21802784 | `HdrHistogram/hdrhistogram-go` |
| `google/ko` | 177010499 | `ko-build/ko` |
| `imdario/mergo` | 8715072 | `darccio/mergo` |
| `go-redis/redis` | 5179099 | `redis/go-redis` |

## Proposed Dataset A universe (fixed 9 x 12 order)

| Domain | Order | Proposed slug | Repository ID | Canonical full name | Status |
|---|---:|---|---:|---|---|
| serialization/parsing | 1 | `bytedance/sonic` | 370557198 | `bytedance/sonic` | CANONICAL_AT_FREEZE |
| serialization/parsing | 2 | `tidwall/sjson` | 71305027 | `tidwall/sjson` | CANONICAL_AT_FREEZE |
| serialization/parsing | 3 | `segmentio/encoding` | 225696514 | `segmentio/encoding` | CANONICAL_AT_FREEZE |
| serialization/parsing | 4 | `vmihailenco/msgpack` | 6417158 | `vmihailenco/msgpack` | CANONICAL_AT_FREEZE |
| serialization/parsing | 5 | `mholt/archiver` | 55814200 | `mholt/archiver` | CANONICAL_AT_FREEZE |
| serialization/parsing | 6 | `bufbuild/protocompile` | 523767396 | `bufbuild/protocompile` | CANONICAL_AT_FREEZE |
| serialization/parsing | 7 | `emicklei/proto` | 80157540 | `emicklei/proto` | CANONICAL_AT_FREEZE |
| serialization/parsing | 8 | `ulikunitz/xz` | 23000858 | `ulikunitz/xz` | CANONICAL_AT_FREEZE |
| serialization/parsing | 9 | `google/flatbuffers` | 19953044 | `google/flatbuffers` | CANONICAL_AT_FREEZE |
| serialization/parsing | 10 | `pelletier/go-toml` | 8393979 | `pelletier/go-toml` | CANONICAL_AT_FREEZE |
| serialization/parsing | 11 | `minio/simdjson-go` | 239568408 | `minio/simdjson-go` | CANONICAL_AT_FREEZE |
| serialization/parsing | 12 | `goccy/go-yaml` | 213852395 | `goccy/go-yaml` | CANONICAL_AT_FREEZE |
| validation | 1 | `qri-io/jsonschema` | 117295809 | `qri-io/jsonschema` | CANONICAL_AT_FREEZE |
| validation | 2 | `swaggest/jsonschema-go` | 223887579 | `swaggest/jsonschema-go` | CANONICAL_AT_FREEZE |
| validation | 3 | `invopop/jsonschema` | 458653303 | `invopop/jsonschema` | CANONICAL_AT_FREEZE |
| validation | 4 | `google/cel-go` | 124602093 | `cel-expr/cel-go` | REDIRECTED_ALIAS |
| validation | 5 | `open-policy-agent/opa` | 48714685 | `open-policy-agent/opa` | CANONICAL_AT_FREEZE |
| validation | 6 | `hapijs/joi` | 5830987 | `hapijs/joi` | CANONICAL_AT_FREEZE |
| validation | 7 | `express-validator/express-validator` | 2518028 | `express-validator/express-validator` | CANONICAL_AT_FREEZE |
| validation | 8 | `python-jsonschema/jsonschema` | 3072629 | `python-jsonschema/jsonschema` | CANONICAL_AT_FREEZE |
| validation | 9 | `pydantic/pydantic` | 90194616 | `pydantic/pydantic` | CANONICAL_AT_FREEZE |
| validation | 10 | `python-validators/validators` | 13642984 | `python-validators/validators` | CANONICAL_AT_FREEZE |
| validation | 11 | `alecthomas/voluptuous` | 776374 | `alecthomas/voluptuous` | CANONICAL_AT_FREEZE |
| validation | 12 | `networknt/json-schema-validator` | 68291529 | `networknt/json-schema-validator` | CANONICAL_AT_FREEZE |
| security/privacy | 1 | `lestrrat-go/jwx` | 45516769 | `lestrrat-go/jwx` | CANONICAL_AT_FREEZE |
| security/privacy | 2 | `cloudflare/circl` | 147963112 | `cloudflare/circl` | CANONICAL_AT_FREEZE |
| security/privacy | 3 | `smallstep/certificates` | 155658556 | `smallstep/certificates` | CANONICAL_AT_FREEZE |
| security/privacy | 4 | `letsencrypt/boulder` | 28283593 | `letsencrypt/boulder` | CANONICAL_AT_FREEZE |
| security/privacy | 5 | `sigstore/cosign` | 335952417 | `sigstore/cosign` | CANONICAL_AT_FREEZE |
| security/privacy | 6 | `google/go-tpm` | 22929140 | `google/go-tpm` | CANONICAL_AT_FREEZE |
| security/privacy | 7 | `hashicorp/vault` | 31288958 | `hashicorp/vault` | CANONICAL_AT_FREEZE |
| security/privacy | 8 | `FiloSottile/age` | 187403699 | `FiloSottile/age` | CANONICAL_AT_FREEZE |
| security/privacy | 9 | `FiloSottile/mkcert` | 138547797 | `FiloSottile/mkcert` | CANONICAL_AT_FREEZE |
| security/privacy | 10 | `gorilla/sessions` | 6051821 | `gorilla/sessions` | CANONICAL_AT_FREEZE |
| security/privacy | 11 | `alexedwards/scs` | 65221515 | `alexedwards/scs` | CANONICAL_AT_FREEZE |
| security/privacy | 12 | `zmap/zcrypto` | 83994462 | `zmap/zcrypto` | CANONICAL_AT_FREEZE |
| date-time | 1 | `hako/durafmt` | 59328422 | `hako/durafmt` | CANONICAL_AT_FREEZE |
| date-time | 2 | `arrow-py/arrow` | 6750871 | `arrow-py/arrow` | CANONICAL_AT_FREEZE |
| date-time | 3 | `sdispater/pendulum` | 62095504 | `python-pendulum/pendulum` | REDIRECTED_ALIAS |
| date-time | 4 | `scrapinghub/dateparser` | 27086567 | `scrapinghub/dateparser` | CANONICAL_AT_FREEZE |
| date-time | 5 | `kennethreitz/maya` | 76606572 | `kennethreitz/maya` | CANONICAL_AT_FREEZE |
| date-time | 6 | `date-fns/date-fns` | 24841635 | `date-fns/date-fns` | CANONICAL_AT_FREEZE |
| date-time | 7 | `iamkun/dayjs` | 128907699 | `iamkun/dayjs` | CANONICAL_AT_FREEZE |
| date-time | 8 | `wanasit/chrono` | 5297944 | `wanasit/chrono` | CANONICAL_AT_FREEZE |
| date-time | 9 | `moment/luxon` | 47118129 | `moment/luxon` | CANONICAL_AT_FREEZE |
| date-time | 10 | `JodaOrg/joda-time` | 1756350 | `JodaOrg/joda-time` | CANONICAL_AT_FREEZE |
| date-time | 11 | `moment/moment` | 1424470 | `moment/moment` | CANONICAL_AT_FREEZE |
| date-time | 12 | `MenoData/Time4J` | 11652141 | `MenoData/Time4J` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 1 | `willf/bloom` | 1780633 | `bits-and-blooms/bloom` | REDIRECTED_ALIAS |
| data-structure/algorithm | 2 | `willf/bitset` | 1731413 | `bits-and-blooms/bitset` | REDIRECTED_ALIAS |
| data-structure/algorithm | 3 | `google/btree` | 22479136 | `google/btree` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 4 | `tidwall/btree` | 59523321 | `tidwall/btree` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 5 | `yourbasic/graph` | 89629521 | `yourbasic/graph` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 6 | `iancoleman/orderedmap` | 83511806 | `iancoleman/orderedmap` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 7 | `elliotchance/orderedmap` | 221787679 | `elliotchance/orderedmap` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 8 | `huandu/skiplist` | 4111775 | `huandu/skiplist` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 9 | `zyedidia/generic` | 438518303 | `zyedidia/generic` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 10 | `codahale/hdrhistogram` | 21802784 | `HdrHistogram/hdrhistogram-go` | REDIRECTED_ALIAS |
| data-structure/algorithm | 11 | `grantjenks/python-sortedcontainers` | 17144859 | `grantjenks/python-sortedcontainers` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 12 | `dgraph-io/ristretto` | 170366344 | `dgraph-io/ristretto` | CANONICAL_AT_FREEZE |
| build/tooling | 1 | `bufbuild/buf` | 212465715 | `bufbuild/buf` | CANONICAL_AT_FREEZE |
| build/tooling | 2 | `google/go-containerregistry` | 125253663 | `google/go-containerregistry` | CANONICAL_AT_FREEZE |
| build/tooling | 3 | `google/ko` | 177010499 | `ko-build/ko` | REDIRECTED_ALIAS |
| build/tooling | 4 | `goreleaser/nfpm` | 116259506 | `goreleaser/nfpm` | CANONICAL_AT_FREEZE |
| build/tooling | 5 | `reviewdog/reviewdog` | 71133469 | `reviewdog/reviewdog` | CANONICAL_AT_FREEZE |
| build/tooling | 6 | `mvdan/sh` | 49766020 | `mvdan/sh` | CANONICAL_AT_FREEZE |
| build/tooling | 7 | `magefile/mage` | 104261253 | `magefile/mage` | CANONICAL_AT_FREEZE |
| build/tooling | 8 | `urfave/cli` | 11393110 | `urfave/cli` | CANONICAL_AT_FREEZE |
| build/tooling | 9 | `alecthomas/kong` | 128887107 | `alecthomas/kong` | CANONICAL_AT_FREEZE |
| build/tooling | 10 | `charmbracelet/bubbletea` | 233130089 | `charmbracelet/bubbletea` | CANONICAL_AT_FREEZE |
| build/tooling | 11 | `caarlos0/env` | 39808208 | `caarlos0/env` | CANONICAL_AT_FREEZE |
| build/tooling | 12 | `buildpacks/pack` | 138544269 | `buildpacks/pack` | CANONICAL_AT_FREEZE |
| configuration | 1 | `joho/godotenv` | 11759482 | `joho/godotenv` | CANONICAL_AT_FREEZE |
| configuration | 2 | `joeshaw/envdecode` | 18221681 | `joeshaw/envdecode` | CANONICAL_AT_FREEZE |
| configuration | 3 | `sethvargo/go-envconfig` | 269495508 | `sethvargo/go-envconfig` | CANONICAL_AT_FREEZE |
| configuration | 4 | `spf13/cast` | 18413405 | `spf13/cast` | CANONICAL_AT_FREEZE |
| configuration | 5 | `gookit/config` | 140065565 | `gookit/config` | CANONICAL_AT_FREEZE |
| configuration | 6 | `imdario/mergo` | 8715072 | `darccio/mergo` | REDIRECTED_ALIAS |
| configuration | 7 | `magiconair/properties` | 15127266 | `magiconair/properties` | CANONICAL_AT_FREEZE |
| configuration | 8 | `mcuadros/go-defaults` | 15886736 | `mcuadros/go-defaults` | CANONICAL_AT_FREEZE |
| configuration | 9 | `subosito/gotenv` | 12406004 | `subosito/gotenv` | CANONICAL_AT_FREEZE |
| configuration | 10 | `hashicorp/hcl` | 22485114 | `hashicorp/hcl` | CANONICAL_AT_FREEZE |
| configuration | 11 | `naoina/toml` | 24552548 | `naoina/toml` | CANONICAL_AT_FREEZE |
| configuration | 12 | `fatih/structs` | 22284914 | `fatih/structs` | CANONICAL_AT_FREEZE |
| API/error semantics | 1 | `julienschmidt/httprouter` | 14956897 | `julienschmidt/httprouter` | CANONICAL_AT_FREEZE |
| API/error semantics | 2 | `grpc/grpc-go` | 27729907 | `grpc/grpc-go` | CANONICAL_AT_FREEZE |
| API/error semantics | 3 | `gofiber/fiber` | 234231371 | `gofiber/fiber` | CANONICAL_AT_FREEZE |
| API/error semantics | 4 | `zeromicro/go-zero` | 285864199 | `zeromicro/go-zero` | CANONICAL_AT_FREEZE |
| API/error semantics | 5 | `grpc-ecosystem/grpc-gateway` | 33352201 | `grpc-ecosystem/grpc-gateway` | CANONICAL_AT_FREEZE |
| API/error semantics | 6 | `swaggo/swag` | 93928882 | `swaggo/swag` | CANONICAL_AT_FREEZE |
| API/error semantics | 7 | `hashicorp/go-retryablehttp` | 47565506 | `hashicorp/go-retryablehttp` | CANONICAL_AT_FREEZE |
| API/error semantics | 8 | `avast/retry-go` | 98185104 | `avast/retry-go` | CANONICAL_AT_FREEZE |
| API/error semantics | 9 | `cenkalti/backoff` | 17192780 | `cenkalti/backoff` | CANONICAL_AT_FREEZE |
| API/error semantics | 10 | `pkg/errors` | 48643510 | `pkg/errors` | CANONICAL_AT_FREEZE |
| API/error semantics | 11 | `cockroachdb/errors` | 190994178 | `cockroachdb/errors` | CANONICAL_AT_FREEZE |
| API/error semantics | 12 | `uber-go/multierr` | 85069480 | `uber-go/multierr` | CANONICAL_AT_FREEZE |
| other | 1 | `natefinch/lumberjack` | 20831114 | `natefinch/lumberjack` | CANONICAL_AT_FREEZE |
| other | 2 | `rs/xid` | 45938451 | `rs/xid` | CANONICAL_AT_FREEZE |
| other | 3 | `segmentio/ksuid` | 90921999 | `segmentio/ksuid` | CANONICAL_AT_FREEZE |
| other | 4 | `oklog/ulid` | 75744278 | `oklog/ulid` | CANONICAL_AT_FREEZE |
| other | 5 | `hashicorp/raft` | 14128006 | `hashicorp/raft` | CANONICAL_AT_FREEZE |
| other | 6 | `hashicorp/memberlist` | 12712630 | `hashicorp/memberlist` | CANONICAL_AT_FREEZE |
| other | 7 | `golang/sync` | 45226685 | `golang/sync` | CANONICAL_AT_FREEZE |
| other | 8 | `jackc/pgx` | 9120526 | `jackc/pgx` | CANONICAL_AT_FREEZE |
| other | 9 | `go-sql-driver/mysql` | 7083242 | `go-sql-driver/mysql` | CANONICAL_AT_FREEZE |
| other | 10 | `go-redis/redis` | 5179099 | `redis/go-redis` | REDIRECTED_ALIAS |
| other | 11 | `dgraph-io/badger` | 80087836 | `dgraph-io/badger` | CANONICAL_AT_FREEZE |
| other | 12 | `cockroachdb/pebble` | 141339868 | `cockroachdb/pebble` | CANONICAL_AT_FREEZE |

## Prior universe (75 recorded slugs)

| Prior origin | Order | Recorded slug | Repository ID | Canonical full name | Status |
|---|---:|---|---:|---|---|
| eligibility_universe_27 | 1 | `tidwall/pretty` | 85610539 | `tidwall/pretty` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 2 | `mailru/easyjson` | 52589524 | `mailru/easyjson` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 3 | `json-iterator/go` | 75135036 | `json-iterator/go` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 4 | `xeipuuv/gojsonschema` | 8430202 | `xeipuuv/gojsonschema` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 5 | `santhosh-tekuri/jsonschema` | 90798191 | `santhosh-tekuri/jsonschema` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 6 | `ajv-validator/ajv` | 35914020 | `ajv-validator/ajv` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 7 | `square/go-jose` | 26651710 | `square/go-jose` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 8 | `caddyserver/certmagic` | 161109499 | `caddyserver/certmagic` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 9 | `golang/oauth2` | 18765044 | `golang/oauth2` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 10 | `araddon/dateparse` | 18980240 | `araddon/dateparse` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 11 | `adhocore/gronx` | 360052118 | `adhocore/gronx` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 12 | `mileusna/ical` | UNRESOLVED | `UNRESOLVED` | UNRESOLVED_NOT_FOUND |
| eligibility_universe_27 | 13 | `workiva/go-datastructures` | 25923208 | `Workiva/go-datastructures` | CANONICAL_CASE_NORMALIZED |
| eligibility_universe_27 | 14 | `smallnest/queue` | 285814849 | `smallnest/queue` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 15 | `zoumo/goset` | 101388126 | `zoumo/goset` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 16 | `goreleaser/goreleaser` | 77071454 | `goreleaser/goreleaser` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 17 | `google/wire` | 159540440 | `google/wire` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 18 | `mgechev/revive` | 96237042 | `mgechev/revive` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 19 | `alexflint/go-arg` | 45324348 | `alexflint/go-arg` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 20 | `kelseyhightower/envconfig` | 14179252 | `kelseyhightower/envconfig` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 21 | `ilyakaznacheev/cleanenv` | 196602978 | `ilyakaznacheev/cleanenv` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 22 | `valyala/fasthttp` | 44498957 | `valyala/fasthttp` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 23 | `go-kit/kit` | 30215630 | `go-kit/kit` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 24 | `labstack/echo` | 31504491 | `labstack/echo` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 25 | `uber-go/zap` | 52034309 | `uber-go/zap` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 26 | `golang/groupcache` | 11593442 | `golang/groupcache` | CANONICAL_AT_FREEZE |
| eligibility_universe_27 | 27 | `etcd-io/bbolt` | 94593596 | `etcd-io/bbolt` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 1 | `arran4/golang-ical` | 122020780 | `arran4/golang-ical` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 2 | `go-co-op/gocron` | 248790367 | `go-co-op/gocron` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 3 | `dateutil/dateutil` | 26876372 | `dateutil/dateutil` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 4 | `go-yaml/yaml` | 17451182 | `go-yaml/yaml` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 5 | `BurntSushi/toml` | 8425622 | `BurntSushi/toml` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 6 | `go-playground/validator` | 30711774 | `go-playground/validator` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 7 | `validatorjs/validator.js` | 965782 | `validatorjs/validator.js` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 8 | `scylladb/go-set` | 143122800 | `scylladb/go-set` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 9 | `google/diff-match-patch` | 118660123 | `google/diff-match-patch` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 10 | `go-task/task` | 83252983 | `go-task/task` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 11 | `cli/go-gh` | 401809473 | `cli/go-gh` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 12 | `mattn/go-sqlite3` | 2755696 | `mattn/go-sqlite3` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 13 | `goccy/go-json` | 256961429 | `goccy/go-json` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 14 | `PuerkitoBio/goquery` | 5594766 | `PuerkitoBio/goquery` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 15 | `asaskevich/govalidator` | 21034555 | `asaskevich/govalidator` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 16 | `google/uuid` | 51620247 | `google/uuid` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 17 | `golang-jwt/jwt` | 368683828 | `golang-jwt/jwt` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 18 | `robfig/cron` | 4925652 | `robfig/cron` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 19 | `emirpasic/gods` | 31660590 | `emirpasic/gods` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 20 | `golang-migrate/migrate` | 118105436 | `golang-migrate/migrate` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 21 | `spf13/viper` | 18369373 | `spf13/viper` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 22 | `spf13/cobra` | 12574344 | `spf13/cobra` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 23 | `go-resty/resty` | 41561105 | `go-resty/resty` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 24 | `sirupsen/logrus` | 13628513 | `sirupsen/logrus` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 25 | `tidwall/gjson` | 65434192 | `tidwall/gjson` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 26 | `alecthomas/participle` | 62147469 | `alecthomas/participle` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 27 | `go-ozzo/ozzo-validation` | 61687013 | `go-ozzo/ozzo-validation` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 28 | `gookit/validate` | 141109175 | `gookit/validate` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 29 | `sethvargo/go-password` | 110257592 | `sethvargo/go-password` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 30 | `golang-module/carbon` | 1128293260 | `golang-module/carbon` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 31 | `gammazero/deque` | 130787782 | `gammazero/deque` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 32 | `golangci/golangci-lint` | 132145189 | `golangci/golangci-lint` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 33 | `knadh/koanf` | 192480120 | `knadh/koanf` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 34 | `spf13/pflag` | 12488845 | `spf13/pflag` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 35 | `gin-gonic/gin` | 20904437 | `gin-gonic/gin` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 36 | `rs/zerolog` | 91054480 | `rs/zerolog` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 37 | `mitchellh/mapstructure` | 10166531 | `mitchellh/mapstructure` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 38 | `google/go-cmp` | 96570421 | `google/go-cmp` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 39 | `hashicorp/go-multierror` | 28054085 | `hashicorp/go-multierror` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 40 | `pquerna/otp` | 28425122 | `pquerna/otp` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 41 | `samber/lo` | 465303307 | `samber/lo` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 42 | `spf13/afero` | 25872841 | `spf13/afero` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 43 | `stretchr/testify` | 6247705 | `stretchr/testify` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 44 | `miekg/dns` | 815644 | `miekg/dns` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 45 | `gorilla/websocket` | 13624859 | `gorilla/websocket` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 46 | `go-chi/chi` | 44344606 | `go-chi/chi` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 47 | `streadway/amqp` | 4141925 | `streadway/amqp` | CANONICAL_AT_FREEZE |
| expanded_prior_48 | 48 | `prometheus/client_golang` | 7823926 | `prometheus/client_golang` | CANONICAL_AT_FREEZE |

## Replay

```powershell
python evidence-gated-task-sufficiency-00/audit_repository_identity.py --date 2026-08-24
```

The machine-readable companion is `SOURCE-IDENTITY-AUDIT.json`.
