# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — DATASET-B-SOURCE-UNIVERSE-AUDIT

```text
status       : DATASET_B_UNIVERSE_AUDITED (metadata-only; protocol
               freeze pending review)
audit_date   : 2026-08-25
branch       : codex/evidence-gated-task-sufficiency-00
scope        : Dataset B exact source universe + identity constraints
no issue metadata read : YES (no issue enumeration / title / body / semantics)
```

## Check results

```text
proposed Dataset B slugs         = 216 (24 x 9 domains)
resolved repository identities  = 216
unique repository IDs           = 216
duplicate repository IDs        = 0
B IDs ∩ frozen Dataset A IDs    = EMPTY
B IDs ∩ prior evidence IDs      = EMPTY
unresolved-prior-token name guard hits = 0
redirected aliases              = 9
unresolved                      = 0
```

## Identity rule (locked)

```text
Authoritative frozen source identity = github_repository_id.
canonical_full_name is frozen descriptive metadata; proposed slug is
the input alias at draft time.
A later rename that preserves repository_id does NOT alter the frozen
source identity.
If two proposed slugs resolve to the same repository_id:
  HOLD_DATASET_B_SOURCE_IDENTITY_COLLISION
If novelty by repository_id is non-empty (vs frozen Dataset A or prior):
  HOLD_DATASET_B_SOURCE_NOVELTY_FAILURE
```

## Redirected aliases (9)

| proposed slug | repository_id | canonical full name |
|---|---:|---|
| `containers/buildah` | 80134675 | `podman-container-tools/buildah` |
| `containers/skopeo` | 53356367 | `podman-container-tools/skopeo` |
| `eclipse/eclipse-collections` | 46803767 | `eclipse-collections/eclipse-collections` |
| `kiorky/croniter` | 420394097 | `pallets-eco/croniter` |
| `gocql/gocql` | 5561238 | `apache/cassandra-gocql-driver` |
| `envoyproxy/protoc-gen-validate` | 105711679 | `bufbuild/protoc-gen-validate` |
| `antonmedv/expr` | 140958903 | `expr-lang/expr` |
| `google/cel-spec` | 102390943 | `cel-expr/cel-spec` |
| `fge/json-schema-validator` | 1963085 | `java-json-tools/json-schema-validator` |

## Proposed Dataset B universe (216; fixed within-domain order)

| domain | order | proposed slug | repository_id | canonical full name | status |
|---|---|---|---:|---|---|
| API/error semantics | 1 | `gorilla/mux` | 6051812 | `gorilla/mux` | CANONICAL_AT_FREEZE |
| API/error semantics | 2 | `gorilla/handlers` | 7951393 | `gorilla/handlers` | CANONICAL_AT_FREEZE |
| API/error semantics | 3 | `connectrpc/connect-go` | 391811592 | `connectrpc/connect-go` | CANONICAL_AT_FREEZE |
| API/error semantics | 4 | `twitchtv/twirp` | 117710726 | `twitchtv/twirp` | CANONICAL_AT_FREEZE |
| API/error semantics | 5 | `go-kratos/kratos` | 165041732 | `go-kratos/kratos` | CANONICAL_AT_FREEZE |
| API/error semantics | 6 | `juju/errors` | 19595279 | `juju/errors` | CANONICAL_AT_FREEZE |
| API/error semantics | 7 | `joomcode/errorx` | 145090975 | `joomcode/errorx` | CANONICAL_AT_FREEZE |
| API/error semantics | 8 | `grpc-ecosystem/go-grpc-middleware` | 58821882 | `grpc-ecosystem/go-grpc-middleware` | CANONICAL_AT_FREEZE |
| API/error semantics | 9 | `go-openapi/runtime` | 56456338 | `go-openapi/runtime` | CANONICAL_AT_FREEZE |
| API/error semantics | 10 | `go-openapi/errors` | 56424832 | `go-openapi/errors` | CANONICAL_AT_FREEZE |
| API/error semantics | 11 | `kataras/iris` | 50709152 | `kataras/iris` | CANONICAL_AT_FREEZE |
| API/error semantics | 12 | `gobuffalo/buffalo` | 25594973 | `gobuffalo/buffalo` | CANONICAL_AT_FREEZE |
| API/error semantics | 13 | `beego/beego` | 3577919 | `beego/beego` | CANONICAL_AT_FREEZE |
| API/error semantics | 14 | `go-swagger/go-swagger` | 26726495 | `go-swagger/go-swagger` | CANONICAL_AT_FREEZE |
| API/error semantics | 15 | `oapi-codegen/oapi-codegen` | 173009358 | `oapi-codegen/oapi-codegen` | CANONICAL_AT_FREEZE |
| API/error semantics | 16 | `tokio-rs/axum` | 372172254 | `tokio-rs/axum` | CANONICAL_AT_FREEZE |
| API/error semantics | 17 | `actix/actix-web` | 105379569 | `actix/actix-web` | CANONICAL_AT_FREEZE |
| API/error semantics | 18 | `fastapi/fastapi` | 160919119 | `fastapi/fastapi` | CANONICAL_AT_FREEZE |
| API/error semantics | 19 | `pallets/flask` | 596892 | `pallets/flask` | CANONICAL_AT_FREEZE |
| API/error semantics | 20 | `expressjs/express` | 237159 | `expressjs/express` | CANONICAL_AT_FREEZE |
| API/error semantics | 21 | `fastify/fastify` | 69495170 | `fastify/fastify` | CANONICAL_AT_FREEZE |
| API/error semantics | 22 | `koajs/koa` | 11551538 | `koajs/koa` | CANONICAL_AT_FREEZE |
| API/error semantics | 23 | `eclipse-ee4j/jersey` | 129954828 | `eclipse-ee4j/jersey` | CANONICAL_AT_FREEZE |
| API/error semantics | 24 | `spring-projects/spring-boot` | 6296790 | `spring-projects/spring-boot` | CANONICAL_AT_FREEZE |
| build/tooling | 1 | `cli/cli` | 212613049 | `cli/cli` | CANONICAL_AT_FREEZE |
| build/tooling | 2 | `helm/helm` | 43723161 | `helm/helm` | CANONICAL_AT_FREEZE |
| build/tooling | 3 | `argoproj/argo-cd` | 120896210 | `argoproj/argo-cd` | CANONICAL_AT_FREEZE |
| build/tooling | 4 | `hashicorp/packer` | 8966356 | `hashicorp/packer` | CANONICAL_AT_FREEZE |
| build/tooling | 5 | `containers/buildah` | 80134675 | `podman-container-tools/buildah` | REDIRECTED_ALIAS |
| build/tooling | 6 | `containers/skopeo` | 53356367 | `podman-container-tools/skopeo` | REDIRECTED_ALIAS |
| build/tooling | 7 | `evanw/esbuild` | 61137153 | `evanw/esbuild` | CANONICAL_AT_FREEZE |
| build/tooling | 8 | `swc-project/swc` | 115110181 | `swc-project/swc` | CANONICAL_AT_FREEZE |
| build/tooling | 9 | `rhysd/actionlint` | 370668507 | `rhysd/actionlint` | CANONICAL_AT_FREEZE |
| build/tooling | 10 | `renovatebot/renovate` | 76734068 | `renovatebot/renovate` | CANONICAL_AT_FREEZE |
| build/tooling | 11 | `gohugoio/hugo` | 11180687 | `gohugoio/hugo` | CANONICAL_AT_FREEZE |
| build/tooling | 12 | `dominikh/go-tools` | 79954708 | `dominikh/go-tools` | CANONICAL_AT_FREEZE |
| build/tooling | 13 | `mvdan/gofumpt` | 178628673 | `mvdan/gofumpt` | CANONICAL_AT_FREEZE |
| build/tooling | 14 | `psf/black` | 125266328 | `psf/black` | CANONICAL_AT_FREEZE |
| build/tooling | 15 | `astral-sh/ruff` | 523043277 | `astral-sh/ruff` | CANONICAL_AT_FREEZE |
| build/tooling | 16 | `prettier/prettier` | 75104123 | `prettier/prettier` | CANONICAL_AT_FREEZE |
| build/tooling | 17 | `biomejs/biome` | 671654508 | `biomejs/biome` | CANONICAL_AT_FREEZE |
| build/tooling | 18 | `bitfield/script` | 182416829 | `bitfield/script` | CANONICAL_AT_FREEZE |
| build/tooling | 19 | `google/pprof` | 50629145 | `google/pprof` | CANONICAL_AT_FREEZE |
| build/tooling | 20 | `google/gops` | 73430589 | `google/gops` | CANONICAL_AT_FREEZE |
| build/tooling | 21 | `uber-go/automaxprocs` | 90336564 | `uber-go/automaxprocs` | CANONICAL_AT_FREEZE |
| build/tooling | 22 | `docker/cli` | 88013053 | `docker/cli` | CANONICAL_AT_FREEZE |
| build/tooling | 23 | `bazelbuild/bazel` | 20773773 | `bazelbuild/bazel` | CANONICAL_AT_FREEZE |
| build/tooling | 24 | `kubernetes/kubernetes` | 20580498 | `kubernetes/kubernetes` | CANONICAL_AT_FREEZE |
| configuration | 1 | `creasty/defaults` | 88877036 | `creasty/defaults` | CANONICAL_AT_FREEZE |
| configuration | 2 | `go-ini/ini` | 28173298 | `go-ini/ini` | CANONICAL_AT_FREEZE |
| configuration | 3 | `go-gcfg/gcfg` | 40902332 | `go-gcfg/gcfg` | CANONICAL_AT_FREEZE |
| configuration | 4 | `zclconf/go-cty` | 81672101 | `zclconf/go-cty` | CANONICAL_AT_FREEZE |
| configuration | 5 | `hjson/hjson-go` | 65054088 | `hjson/hjson-go` | CANONICAL_AT_FREEZE |
| configuration | 6 | `kubernetes-sigs/yaml` | 155749886 | `kubernetes-sigs/yaml` | CANONICAL_AT_FREEZE |
| configuration | 7 | `ghodss/yaml` | 27359298 | `ghodss/yaml` | CANONICAL_AT_FREEZE |
| configuration | 8 | `google/go-jsonnet` | 52051221 | `google/go-jsonnet` | CANONICAL_AT_FREEZE |
| configuration | 9 | `jessevdk/go-flags` | 5629366 | `jessevdk/go-flags` | CANONICAL_AT_FREEZE |
| configuration | 10 | `alecthomas/kingpin` | 19794451 | `alecthomas/kingpin` | CANONICAL_AT_FREEZE |
| configuration | 11 | `namsral/flag` | 18597420 | `namsral/flag` | CANONICAL_AT_FREEZE |
| configuration | 12 | `mitchellh/go-homedir` | 23121609 | `mitchellh/go-homedir` | CANONICAL_AT_FREEZE |
| configuration | 13 | `peterbourgon/ff` | 102001041 | `peterbourgon/ff` | CANONICAL_AT_FREEZE |
| configuration | 14 | `drone/envsubst` | 79103485 | `drone/envsubst` | CANONICAL_AT_FREEZE |
| configuration | 15 | `a8m/envsubst` | 57315228 | `a8m/envsubst` | CANONICAL_AT_FREEZE |
| configuration | 16 | `toml-lang/toml` | 8385616 | `toml-lang/toml` | CANONICAL_AT_FREEZE |
| configuration | 17 | `json5/json5` | 4463453 | `json5/json5` | CANONICAL_AT_FREEZE |
| configuration | 18 | `adrg/xdg` | 23218292 | `adrg/xdg` | CANONICAL_AT_FREEZE |
| configuration | 19 | `twpayne/go-xdg` | 161671804 | `twpayne/go-xdg` | CANONICAL_AT_FREEZE |
| configuration | 20 | `golobby/container` | 210399392 | `golobby/container` | CANONICAL_AT_FREEZE |
| configuration | 21 | `gobwas/glob` | 47125901 | `gobwas/glob` | CANONICAL_AT_FREEZE |
| configuration | 22 | `mattn/go-zglob` | 47863686 | `mattn/go-zglob` | CANONICAL_AT_FREEZE |
| configuration | 23 | `hashicorp/go-envparse` | 93187806 | `hashicorp/go-envparse` | CANONICAL_AT_FREEZE |
| configuration | 24 | `golobby/config` | 215410533 | `golobby/config` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 1 | `deckarep/golang-set` | 11162159 | `deckarep/golang-set` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 2 | `dghubble/trie` | 27361698 | `dghubble/trie` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 3 | `openacid/slim` | 168801017 | `openacid/slim` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 4 | `ef-ds/deque` | 157300443 | `ef-ds/deque` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 5 | `panjf2000/ants` | 134018330 | `panjf2000/ants` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 6 | `spaolacci/murmur3` | 7974078 | `spaolacci/murmur3` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 7 | `cespare/xxhash` | 66737655 | `cespare/xxhash` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 8 | `zeebo/xxh3` | 176172924 | `zeebo/xxh3` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 9 | `dgryski/go-farm` | 20018851 | `dgryski/go-farm` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 10 | `networkx/networkx` | 890377 | `networkx/networkx` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 11 | `armon/go-radix` | 22491681 | `armon/go-radix` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 12 | `golang/exp` | 27522247 | `golang/exp` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 13 | `gonum/gonum` | 86164982 | `gonum/gonum` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 14 | `jab/bidict` | 24373694 | `jab/bidict` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 15 | `js-sdsl/js-sdsl` | 439427889 | `js-sdsl/js-sdsl` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 16 | `lemire/FastPriorityQueue.js` | 43456028 | `lemire/FastPriorityQueue.js` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 17 | `vigna/fastutil` | 35437397 | `vigna/fastutil` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 18 | `jgrapht/jgrapht` | 3969325 | `jgrapht/jgrapht` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 19 | `google/guava` | 20300177 | `google/guava` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 20 | `carrotsearch/hppc` | 1397974 | `carrotsearch/hppc` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 21 | `eclipse/eclipse-collections` | 46803767 | `eclipse-collections/eclipse-collections` | REDIRECTED_ALIAS |
| data-structure/algorithm | 22 | `hashicorp/go-immutable-radix` | 36683065 | `hashicorp/go-immutable-radix` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 23 | `hashicorp/golang-lru` | 22700054 | `hashicorp/golang-lru` | CANONICAL_AT_FREEZE |
| data-structure/algorithm | 24 | `allegro/bigcache` | 54539060 | `allegro/bigcache` | CANONICAL_AT_FREEZE |
| date-time | 1 | `fitnr/convertdate` | 21275228 | `fitnr/convertdate` | CANONICAL_AT_FREEZE |
| date-time | 2 | `benbjohnson/clock` | 23362234 | `benbjohnson/clock` | CANONICAL_AT_FREEZE |
| date-time | 3 | `myusuf3/delorean` | 2420190 | `myusuf3/delorean` | CANONICAL_AT_FREEZE |
| date-time | 4 | `adamchainz/time-machine` | 259841110 | `adamchainz/time-machine` | CANONICAL_AT_FREEZE |
| date-time | 5 | `spulec/freezegun` | 7106250 | `spulec/freezegun` | CANONICAL_AT_FREEZE |
| date-time | 6 | `bear/parsedatetime` | 5775977 | `bear/parsedatetime` | CANONICAL_AT_FREEZE |
| date-time | 7 | `kiorky/croniter` | 420394097 | `pallets-eco/croniter` | REDIRECTED_ALIAS |
| date-time | 8 | `vercel/ms` | 3655872 | `vercel/ms` | CANONICAL_AT_FREEZE |
| date-time | 9 | `sindresorhus/pretty-ms` | 17945902 | `sindresorhus/pretty-ms` | CANONICAL_AT_FREEZE |
| date-time | 10 | `EvanHahn/HumanizeDuration.js` | 11379851 | `EvanHahn/HumanizeDuration.js` | CANONICAL_AT_FREEZE |
| date-time | 11 | `ThreeTen/threetenbp` | 7631422 | `ThreeTen/threetenbp` | CANONICAL_AT_FREEZE |
| date-time | 12 | `ThreeTen/threeten-extra` | 6742151 | `ThreeTen/threeten-extra` | CANONICAL_AT_FREEZE |
| date-time | 13 | `olebedev/when` | 77456467 | `olebedev/when` | CANONICAL_AT_FREEZE |
| date-time | 14 | `xhit/go-str2duration` | 237726800 | `xhit/go-str2duration` | CANONICAL_AT_FREEZE |
| date-time | 15 | `rickb777/date` | 46753215 | `rickb777/date` | CANONICAL_AT_FREEZE |
| date-time | 16 | `rickb777/period` | 454736244 | `rickb777/period` | CANONICAL_AT_FREEZE |
| date-time | 17 | `moment/moment-timezone` | 4268140 | `moment/moment-timezone` | CANONICAL_AT_FREEZE |
| date-time | 18 | `spencermountain/spacetime` | 82820698 | `spencermountain/spacetime` | CANONICAL_AT_FREEZE |
| date-time | 19 | `chronotope/chrono` | 18210201 | `chronotope/chrono` | CANONICAL_AT_FREEZE |
| date-time | 20 | `time-rs/time` | 26459635 | `time-rs/time` | CANONICAL_AT_FREEZE |
| date-time | 21 | `chronotope/chrono-tz` | 70352157 | `chronotope/chrono-tz` | CANONICAL_AT_FREEZE |
| date-time | 22 | `nodatime/nodatime` | 32252455 | `nodatime/nodatime` | CANONICAL_AT_FREEZE |
| date-time | 23 | `briannesbitt/Carbon` | 5724990 | `briannesbitt/Carbon` | CANONICAL_AT_FREEZE |
| date-time | 24 | `mojombo/chronic` | 144 | `mojombo/chronic` | CANONICAL_AT_FREEZE |
| other | 1 | `gofrs/uuid` | 140785428 | `gofrs/uuid` | CANONICAL_AT_FREEZE |
| other | 2 | `bwmarrin/snowflake` | 59693338 | `bwmarrin/snowflake` | CANONICAL_AT_FREEZE |
| other | 3 | `patrickmn/go-cache` | 3087541 | `patrickmn/go-cache` | CANONICAL_AT_FREEZE |
| other | 4 | `coocood/freecache` | 34795642 | `coocood/freecache` | CANONICAL_AT_FREEZE |
| other | 5 | `mongodb/mongo-go-driver` | 81355383 | `mongodb/mongo-go-driver` | CANONICAL_AT_FREEZE |
| other | 6 | `lib/pq` | 3698588 | `lib/pq` | CANONICAL_AT_FREEZE |
| other | 7 | `gocql/gocql` | 5561238 | `apache/cassandra-gocql-driver` | REDIRECTED_ALIAS |
| other | 8 | `grafana/loki` | 129717717 | `grafana/loki` | CANONICAL_AT_FREEZE |
| other | 9 | `open-telemetry/opentelemetry-go` | 187086161 | `open-telemetry/opentelemetry-go` | CANONICAL_AT_FREEZE |
| other | 10 | `apex/log` | 48392478 | `apex/log` | CANONICAL_AT_FREEZE |
| other | 11 | `uber-go/atomic` | 59526988 | `uber-go/atomic` | CANONICAL_AT_FREEZE |
| other | 12 | `uber-go/fx` | 72056048 | `uber-go/fx` | CANONICAL_AT_FREEZE |
| other | 13 | `golang/glog` | 11440704 | `golang/glog` | CANONICAL_AT_FREEZE |
| other | 14 | `shirou/gopsutil` | 18906266 | `shirou/gopsutil` | CANONICAL_AT_FREEZE |
| other | 15 | `dustin/go-humanize` | 3168225 | `dustin/go-humanize` | CANONICAL_AT_FREEZE |
| other | 16 | `bradfitz/gomemcache` | 1968362 | `bradfitz/gomemcache` | CANONICAL_AT_FREEZE |
| other | 17 | `etcd-io/etcd` | 11225014 | `etcd-io/etcd` | CANONICAL_AT_FREEZE |
| other | 18 | `hashicorp/consul` | 14125254 | `hashicorp/consul` | CANONICAL_AT_FREEZE |
| other | 19 | `coredns/coredns` | 54230994 | `coredns/coredns` | CANONICAL_AT_FREEZE |
| other | 20 | `Masterminds/sprig` | 14605416 | `Masterminds/sprig` | CANONICAL_AT_FREEZE |
| other | 21 | `census-instrumentation/opencensus-go` | 81387692 | `census-instrumentation/opencensus-go` | CANONICAL_AT_FREEZE |
| other | 22 | `gopherjs/gopherjs` | 12418999 | `gopherjs/gopherjs` | CANONICAL_AT_FREEZE |
| other | 23 | `schollz/progressbar` | 108450241 | `schollz/progressbar` | CANONICAL_AT_FREEZE |
| other | 24 | `cheggaaa/pb` | 7004897 | `cheggaaa/pb` | CANONICAL_AT_FREEZE |
| security/privacy | 1 | `golang/crypto` | 27522241 | `golang/crypto` | CANONICAL_AT_FREEZE |
| security/privacy | 2 | `ProtonMail/gopenpgp` | 186550423 | `ProtonMail/gopenpgp` | CANONICAL_AT_FREEZE |
| security/privacy | 3 | `ProtonMail/go-crypto` | 65798922 | `ProtonMail/go-crypto` | CANONICAL_AT_FREEZE |
| security/privacy | 4 | `cloudflare/cfssl` | 21591001 | `cloudflare/cfssl` | CANONICAL_AT_FREEZE |
| security/privacy | 5 | `letsencrypt/pebble` | 74700504 | `letsencrypt/pebble` | CANONICAL_AT_FREEZE |
| security/privacy | 6 | `bettercap/bettercap` | 116576783 | `bettercap/bettercap` | CANONICAL_AT_FREEZE |
| security/privacy | 7 | `projectdiscovery/nuclei` | 252813491 | `projectdiscovery/nuclei` | CANONICAL_AT_FREEZE |
| security/privacy | 8 | `projectdiscovery/httpx` | 267713284 | `projectdiscovery/httpx` | CANONICAL_AT_FREEZE |
| security/privacy | 9 | `quic-go/quic-go` | 55637575 | `quic-go/quic-go` | CANONICAL_AT_FREEZE |
| security/privacy | 10 | `sigstore/sigstore` | 338633268 | `sigstore/sigstore` | CANONICAL_AT_FREEZE |
| security/privacy | 11 | `sigstore/rekor` | 272963353 | `sigstore/rekor` | CANONICAL_AT_FREEZE |
| security/privacy | 12 | `sigstore/fulcio` | 341596960 | `sigstore/fulcio` | CANONICAL_AT_FREEZE |
| security/privacy | 13 | `notaryproject/notation` | 257347648 | `notaryproject/notation` | CANONICAL_AT_FREEZE |
| security/privacy | 14 | `gorilla/securecookie` | 6051826 | `gorilla/securecookie` | CANONICAL_AT_FREEZE |
| security/privacy | 15 | `alexedwards/argon2id` | 161517669 | `alexedwards/argon2id` | CANONICAL_AT_FREEZE |
| security/privacy | 16 | `coreos/go-oidc` | 38275789 | `coreos/go-oidc` | CANONICAL_AT_FREEZE |
| security/privacy | 17 | `dexidp/dex` | 40916314 | `dexidp/dex` | CANONICAL_AT_FREEZE |
| security/privacy | 18 | `keycloak/keycloak` | 11125589 | `keycloak/keycloak` | CANONICAL_AT_FREEZE |
| security/privacy | 19 | `ory/hydra` | 36071697 | `ory/hydra` | CANONICAL_AT_FREEZE |
| security/privacy | 20 | `ory/fosite` | 48582772 | `ory/fosite` | CANONICAL_AT_FREEZE |
| security/privacy | 21 | `google/certificate-transparency-go` | 90636971 | `google/certificate-transparency-go` | CANONICAL_AT_FREEZE |
| security/privacy | 22 | `mholt/acmez` | 241490489 | `mholt/acmez` | CANONICAL_AT_FREEZE |
| security/privacy | 23 | `auth0/go-jwt-middleware` | 27879069 | `auth0/go-jwt-middleware` | CANONICAL_AT_FREEZE |
| security/privacy | 24 | `zalando/go-keyring` | 63615252 | `zalando/go-keyring` | CANONICAL_AT_FREEZE |
| serialization/parsing | 1 | `klauspost/compress` | 39468142 | `klauspost/compress` | CANONICAL_AT_FREEZE |
| serialization/parsing | 2 | `dsnet/compress` | 44418103 | `dsnet/compress` | CANONICAL_AT_FREEZE |
| serialization/parsing | 3 | `mikefarah/yq` | 43225113 | `mikefarah/yq` | CANONICAL_AT_FREEZE |
| serialization/parsing | 4 | `itchyny/gojq` | 180954037 | `itchyny/gojq` | CANONICAL_AT_FREEZE |
| serialization/parsing | 5 | `tdewolff/minify` | 20015012 | `tdewolff/minify` | CANONICAL_AT_FREEZE |
| serialization/parsing | 6 | `tdewolff/parse` | 27245611 | `tdewolff/parse` | CANONICAL_AT_FREEZE |
| serialization/parsing | 7 | `yuin/goldmark` | 183616214 | `yuin/goldmark` | CANONICAL_AT_FREEZE |
| serialization/parsing | 8 | `gomarkdown/markdown` | 118966310 | `gomarkdown/markdown` | CANONICAL_AT_FREEZE |
| serialization/parsing | 9 | `russross/blackfriday` | 1812190 | `russross/blackfriday` | CANONICAL_AT_FREEZE |
| serialization/parsing | 10 | `pmezard/go-difflib` | 13722766 | `pmezard/go-difflib` | CANONICAL_AT_FREEZE |
| serialization/parsing | 11 | `sergi/go-diff` | 7148036 | `sergi/go-diff` | CANONICAL_AT_FREEZE |
| serialization/parsing | 12 | `andybalholm/cascadia` | 33015820 | `andybalholm/cascadia` | CANONICAL_AT_FREEZE |
| serialization/parsing | 13 | `antchfx/htmlquery` | 113114020 | `antchfx/htmlquery` | CANONICAL_AT_FREEZE |
| serialization/parsing | 14 | `antchfx/xmlquery` | 113114040 | `antchfx/xmlquery` | CANONICAL_AT_FREEZE |
| serialization/parsing | 15 | `antchfx/xpath` | 70380104 | `antchfx/xpath` | CANONICAL_AT_FREEZE |
| serialization/parsing | 16 | `dlclark/regexp2` | 48867725 | `dlclark/regexp2` | CANONICAL_AT_FREEZE |
| serialization/parsing | 17 | `masterminds/semver` | 43896280 | `masterminds/semver` | CANONICAL_AT_FREEZE |
| serialization/parsing | 18 | `hashicorp/go-version` | 18127628 | `hashicorp/go-version` | CANONICAL_AT_FREEZE |
| serialization/parsing | 19 | `coreos/go-semver` | 11676453 | `coreos/go-semver` | CANONICAL_AT_FREEZE |
| serialization/parsing | 20 | `blang/semver` | 21400970 | `blang/semver` | CANONICAL_AT_FREEZE |
| serialization/parsing | 21 | `golang/text` | 27522295 | `golang/text` | CANONICAL_AT_FREEZE |
| serialization/parsing | 22 | `cockroachdb/apd` | 75918965 | `cockroachdb/apd` | CANONICAL_AT_FREEZE |
| serialization/parsing | 23 | `shopspring/decimal` | 31333618 | `shopspring/decimal` | CANONICAL_AT_FREEZE |
| serialization/parsing | 24 | `microcosm-cc/bluemonday` | 14570749 | `microcosm-cc/bluemonday` | CANONICAL_AT_FREEZE |
| validation | 1 | `envoyproxy/protoc-gen-validate` | 105711679 | `bufbuild/protoc-gen-validate` | REDIRECTED_ALIAS |
| validation | 2 | `stoplightio/spectral` | 144890632 | `stoplightio/spectral` | CANONICAL_AT_FREEZE |
| validation | 3 | `marshmallow-code/marshmallow` | 14284859 | `marshmallow-code/marshmallow` | CANONICAL_AT_FREEZE |
| validation | 4 | `keleshev/schema` | 5473383 | `keleshev/schema` | CANONICAL_AT_FREEZE |
| validation | 5 | `pyeve/cerberus` | 6155413 | `pyeve/cerberus` | CANONICAL_AT_FREEZE |
| validation | 6 | `jquense/yup` | 24349832 | `jquense/yup` | CANONICAL_AT_FREEZE |
| validation | 7 | `colinhacks/zod` | 245704608 | `colinhacks/zod` | CANONICAL_AT_FREEZE |
| validation | 8 | `ianstormtaylor/superstruct` | 111756715 | `ianstormtaylor/superstruct` | CANONICAL_AT_FREEZE |
| validation | 9 | `hibernate/hibernate-validator` | 972205 | `hibernate/hibernate-validator` | CANONICAL_AT_FREEZE |
| validation | 10 | `jakartaee/validation` | 948148 | `jakartaee/validation` | CANONICAL_AT_FREEZE |
| validation | 11 | `gabriel-vasile/mimetype` | 139405400 | `gabriel-vasile/mimetype` | CANONICAL_AT_FREEZE |
| validation | 12 | `h2non/filetype` | 43056808 | `h2non/filetype` | CANONICAL_AT_FREEZE |
| validation | 13 | `go-validator/validator` | 19276758 | `go-validator/validator` | CANONICAL_AT_FREEZE |
| validation | 14 | `antonmedv/expr` | 140958903 | `expr-lang/expr` | REDIRECTED_ALIAS |
| validation | 15 | `ajv-validator/ajv-formats` | 281084700 | `ajv-validator/ajv-formats` | CANONICAL_AT_FREEZE |
| validation | 16 | `dequelabs/axe-core` | 37205440 | `dequelabs/axe-core` | CANONICAL_AT_FREEZE |
| validation | 17 | `go-openapi/validate` | 56451112 | `go-openapi/validate` | CANONICAL_AT_FREEZE |
| validation | 18 | `getkin/kin-openapi` | 94029207 | `getkin/kin-openapi` | CANONICAL_AT_FREEZE |
| validation | 19 | `google/cel-spec` | 102390943 | `cel-expr/cel-spec` | REDIRECTED_ALIAS |
| validation | 20 | `gookit/filter` | 150399806 | `gookit/filter` | CANONICAL_AT_FREEZE |
| validation | 21 | `fge/json-schema-validator` | 1963085 | `java-json-tools/json-schema-validator` | REDIRECTED_ALIAS |
| validation | 22 | `Keats/validator` | 77428506 | `Keats/validator` | CANONICAL_AT_FREEZE |
| validation | 23 | `python-jsonschema/check-jsonschema` | 327808600 | `python-jsonschema/check-jsonschema` | CANONICAL_AT_FREEZE |
| validation | 24 | `ajv-validator/ajv-keywords` | 60477053 | `ajv-validator/ajv-keywords` | CANONICAL_AT_FREEZE |

## Record hashes

```text
dataset-b/SOURCE-UNIVERSE-RAW.json : 1E01B71795CD86FADC5D57462859956D7EF6DAAC057DADF25FFB84C40A690121
dataset-b/tools/audit_b_universe.py: F4FBF74F4EB7440C0BE6F3A08E02862A115FD2423EB33D8D735805FA205E968B
```

## Boundary

```text
Dataset B issue enumeration       : NOT AUTHORIZED
Dataset B seed acquisition        : NOT AUTHORIZED
Dataset B semantic adjudication   : NOT AUTHORIZED
Model manifest / prompt registry  : NOT AUTHORIZED
Model runs                        : NOT AUTHORIZED
```
