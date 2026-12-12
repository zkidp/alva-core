# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Dataset B Acquisition

```text
terminal : DATASET_B_ACQUISITION_COMPLETE
sources scanned      : 216 / 216
candidates captured  : 186
no_candidate         : 30
infrastructure HOLD  : 0
capture verification : PASS
```

## Per-domain captured candidates

| domain | captured | no_candidate | total |
|---|---:|---:|---:|
| API/error semantics | 21 | 3 | 24 |
| build/tooling | 24 | 0 | 24 |
| configuration | 21 | 3 | 24 |
| data-structure/algorithm | 17 | 7 | 24 |
| date-time | 18 | 6 | 24 |
| other | 22 | 2 | 24 |
| security/privacy | 22 | 2 | 24 |
| serialization/parsing | 20 | 4 | 24 |
| validation | 21 | 3 | 24 |

## Candidate manifest (all 216 sources)

| order | domain | slug | repository_id | result | reason/issue |
|---|---:|---|---:|---|---|
| 1 | API/error semantics | `gorilla/mux` | 6051812 | CANDIDATE_CAPTURED | 781 |
| 2 | API/error semantics | `gorilla/handlers` | 7951393 | CANDIDATE_CAPTURED | 253 |
| 3 | API/error semantics | `connectrpc/connect-go` | 391811592 | CANDIDATE_CAPTURED | 924 |
| 4 | API/error semantics | `twitchtv/twirp` | 117710726 | CANDIDATE_CAPTURED | 330 |
| 5 | API/error semantics | `go-kratos/kratos` | 165041732 | CANDIDATE_CAPTURED | 3868 |
| 6 | API/error semantics | `juju/errors` | 19595279 | CANDIDATE_CAPTURED | 64 |
| 7 | API/error semantics | `joomcode/errorx` | 145090975 | CANDIDATE_CAPTURED | 40 |
| 8 | API/error semantics | `grpc-ecosystem/go-grpc-middleware` | 58821882 | CANDIDATE_CAPTURED | 704 |
| 9 | API/error semantics | `go-openapi/runtime` | 56456338 | CANDIDATE_CAPTURED | 53 |
| 10 | API/error semantics | `go-openapi/errors` | 56424832 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 11 | API/error semantics | `kataras/iris` | 50709152 | CANDIDATE_CAPTURED | 2604 |
| 12 | API/error semantics | `gobuffalo/buffalo` | 25594973 | CANDIDATE_CAPTURED | 2320 |
| 13 | API/error semantics | `beego/beego` | 3577919 | CANDIDATE_CAPTURED | 5911 |
| 14 | API/error semantics | `go-swagger/go-swagger` | 26726495 | CANDIDATE_CAPTURED | 3275 |
| 15 | API/error semantics | `oapi-codegen/oapi-codegen` | 173009358 | CANDIDATE_CAPTURED | 2536 |
| 16 | API/error semantics | `tokio-rs/axum` | 372172254 | CANDIDATE_CAPTURED | 3846 |
| 17 | API/error semantics | `actix/actix-web` | 105379569 | CANDIDATE_CAPTURED | 4188 |
| 18 | API/error semantics | `fastapi/fastapi` | 160919119 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 19 | API/error semantics | `pallets/flask` | 596892 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 20 | API/error semantics | `expressjs/express` | 237159 | CANDIDATE_CAPTURED | 7350 |
| 21 | API/error semantics | `fastify/fastify` | 69495170 | CANDIDATE_CAPTURED | 6043 |
| 22 | API/error semantics | `koajs/koa` | 11551538 | CANDIDATE_CAPTURED | 1973 |
| 23 | API/error semantics | `eclipse-ee4j/jersey` | 129954828 | CANDIDATE_CAPTURED | 6101 |
| 24 | API/error semantics | `spring-projects/spring-boot` | 6296790 | CANDIDATE_CAPTURED | 51367 |
| 25 | build/tooling | `cli/cli` | 212613049 | CANDIDATE_CAPTURED | 14214 |
| 26 | build/tooling | `helm/helm` | 43723161 | CANDIDATE_CAPTURED | 32529 |
| 27 | build/tooling | `argoproj/argo-cd` | 120896210 | CANDIDATE_CAPTURED | 29349 |
| 28 | build/tooling | `hashicorp/packer` | 8966356 | CANDIDATE_CAPTURED | 13687 |
| 29 | build/tooling | `containers/buildah` | 80134675 | CANDIDATE_CAPTURED | 7037 |
| 30 | build/tooling | `containers/skopeo` | 53356367 | CANDIDATE_CAPTURED | 2793 |
| 31 | build/tooling | `evanw/esbuild` | 61137153 | CANDIDATE_CAPTURED | 4520 |
| 32 | build/tooling | `swc-project/swc` | 115110181 | CANDIDATE_CAPTURED | 11468 |
| 33 | build/tooling | `rhysd/actionlint` | 370668507 | CANDIDATE_CAPTURED | 609 |
| 34 | build/tooling | `renovatebot/renovate` | 76734068 | CANDIDATE_CAPTURED | 45421 |
| 35 | build/tooling | `gohugoio/hugo` | 11180687 | CANDIDATE_CAPTURED | 15237 |
| 36 | build/tooling | `dominikh/go-tools` | 79954708 | CANDIDATE_CAPTURED | 1694 |
| 37 | build/tooling | `mvdan/gofumpt` | 178628673 | CANDIDATE_CAPTURED | 225 |
| 38 | build/tooling | `psf/black` | 125266328 | CANDIDATE_CAPTURED | 5328 |
| 39 | build/tooling | `astral-sh/ruff` | 523043277 | CANDIDATE_CAPTURED | 27979 |
| 40 | build/tooling | `prettier/prettier` | 75104123 | CANDIDATE_CAPTURED | 19847 |
| 41 | build/tooling | `biomejs/biome` | 671654508 | CANDIDATE_CAPTURED | 11496 |
| 42 | build/tooling | `bitfield/script` | 182416829 | CANDIDATE_CAPTURED | 236 |
| 43 | build/tooling | `google/pprof` | 50629145 | CANDIDATE_CAPTURED | 789 |
| 44 | build/tooling | `google/gops` | 73430589 | CANDIDATE_CAPTURED | 253 |
| 45 | build/tooling | `uber-go/automaxprocs` | 90336564 | CANDIDATE_CAPTURED | 98 |
| 46 | build/tooling | `docker/cli` | 88013053 | CANDIDATE_CAPTURED | 7226 |
| 47 | build/tooling | `bazelbuild/bazel` | 20773773 | CANDIDATE_CAPTURED | 30800 |
| 48 | build/tooling | `kubernetes/kubernetes` | 20580498 | CANDIDATE_CAPTURED | 141542 |
| 49 | configuration | `creasty/defaults` | 88877036 | CANDIDATE_CAPTURED | 61 |
| 50 | configuration | `go-ini/ini` | 28173298 | CANDIDATE_CAPTURED | 390 |
| 51 | configuration | `go-gcfg/gcfg` | 40902332 | CANDIDATE_CAPTURED | 22 |
| 52 | configuration | `zclconf/go-cty` | 81672101 | CANDIDATE_CAPTURED | 90 |
| 53 | configuration | `hjson/hjson-go` | 65054088 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 54 | configuration | `kubernetes-sigs/yaml` | 155749886 | CANDIDATE_CAPTURED | 45 |
| 55 | configuration | `ghodss/yaml` | 27359298 | CANDIDATE_CAPTURED | 84 |
| 56 | configuration | `google/go-jsonnet` | 52051221 | CANDIDATE_CAPTURED | 786 |
| 57 | configuration | `jessevdk/go-flags` | 5629366 | CANDIDATE_CAPTURED | 149 |
| 58 | configuration | `alecthomas/kingpin` | 19794451 | CANDIDATE_CAPTURED | 90 |
| 59 | configuration | `namsral/flag` | 18597420 | CANDIDATE_CAPTURED | 38 |
| 60 | configuration | `mitchellh/go-homedir` | 23121609 | CANDIDATE_CAPTURED | 30 |
| 61 | configuration | `peterbourgon/ff` | 102001041 | CANDIDATE_CAPTURED | 158 |
| 62 | configuration | `drone/envsubst` | 79103485 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 63 | configuration | `a8m/envsubst` | 57315228 | CANDIDATE_CAPTURED | 70 |
| 64 | configuration | `toml-lang/toml` | 8385616 | CANDIDATE_CAPTURED | 562 |
| 65 | configuration | `json5/json5` | 4463453 | CANDIDATE_CAPTURED | 363 |
| 66 | configuration | `adrg/xdg` | 23218292 | CANDIDATE_CAPTURED | 120 |
| 67 | configuration | `twpayne/go-xdg` | 161671804 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 68 | configuration | `golobby/container` | 210399392 | CANDIDATE_CAPTURED | 57 |
| 69 | configuration | `gobwas/glob` | 47125901 | CANDIDATE_CAPTURED | 3 |
| 70 | configuration | `mattn/go-zglob` | 47863686 | CANDIDATE_CAPTURED | 49 |
| 71 | configuration | `hashicorp/go-envparse` | 93187806 | CANDIDATE_CAPTURED | 13 |
| 72 | configuration | `golobby/config` | 215410533 | CANDIDATE_CAPTURED | 46 |
| 73 | data-structure/algorithm | `deckarep/golang-set` | 11162159 | CANDIDATE_CAPTURED | 182 |
| 74 | data-structure/algorithm | `dghubble/trie` | 27361698 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 75 | data-structure/algorithm | `openacid/slim` | 168801017 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 76 | data-structure/algorithm | `ef-ds/deque` | 157300443 | CANDIDATE_CAPTURED | 10 |
| 77 | data-structure/algorithm | `panjf2000/ants` | 134018330 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 78 | data-structure/algorithm | `spaolacci/murmur3` | 7974078 | CANDIDATE_CAPTURED | 36 |
| 79 | data-structure/algorithm | `cespare/xxhash` | 66737655 | CANDIDATE_CAPTURED | 78 |
| 80 | data-structure/algorithm | `zeebo/xxh3` | 176172924 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 81 | data-structure/algorithm | `dgryski/go-farm` | 20018851 | CANDIDATE_CAPTURED | 20 |
| 82 | data-structure/algorithm | `networkx/networkx` | 890377 | CANDIDATE_CAPTURED | 8829 |
| 83 | data-structure/algorithm | `armon/go-radix` | 22491681 | CANDIDATE_CAPTURED | 27 |
| 84 | data-structure/algorithm | `golang/exp` | 27522247 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 85 | data-structure/algorithm | `gonum/gonum` | 86164982 | CANDIDATE_CAPTURED | 2096 |
| 86 | data-structure/algorithm | `jab/bidict` | 24373694 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 87 | data-structure/algorithm | `js-sdsl/js-sdsl` | 439427889 | CANDIDATE_CAPTURED | 150 |
| 88 | data-structure/algorithm | `lemire/FastPriorityQueue.js` | 43456028 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 89 | data-structure/algorithm | `vigna/fastutil` | 35437397 | CANDIDATE_CAPTURED | 380 |
| 90 | data-structure/algorithm | `jgrapht/jgrapht` | 3969325 | CANDIDATE_CAPTURED | 1010 |
| 91 | data-structure/algorithm | `google/guava` | 20300177 | CANDIDATE_CAPTURED | 8617 |
| 92 | data-structure/algorithm | `carrotsearch/hppc` | 1397974 | CANDIDATE_CAPTURED | 26 |
| 93 | data-structure/algorithm | `eclipse/eclipse-collections` | 46803767 | CANDIDATE_CAPTURED | 1516 |
| 94 | data-structure/algorithm | `hashicorp/go-immutable-radix` | 36683065 | CANDIDATE_CAPTURED | 50 |
| 95 | data-structure/algorithm | `hashicorp/golang-lru` | 22700054 | CANDIDATE_CAPTURED | 230 |
| 96 | data-structure/algorithm | `allegro/bigcache` | 54539060 | CANDIDATE_CAPTURED | 411 |
| 97 | date-time | `fitnr/convertdate` | 21275228 | CANDIDATE_CAPTURED | 60 |
| 98 | date-time | `benbjohnson/clock` | 23362234 | CANDIDATE_CAPTURED | 57 |
| 99 | date-time | `myusuf3/delorean` | 2420190 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 100 | date-time | `adamchainz/time-machine` | 259841110 | CANDIDATE_CAPTURED | 558 |
| 101 | date-time | `spulec/freezegun` | 7106250 | CANDIDATE_CAPTURED | 535 |
| 102 | date-time | `bear/parsedatetime` | 5775977 | CANDIDATE_CAPTURED | 215 |
| 103 | date-time | `kiorky/croniter` | 420394097 | CANDIDATE_CAPTURED | 259 |
| 104 | date-time | `vercel/ms` | 3655872 | CANDIDATE_CAPTURED | 291 |
| 105 | date-time | `sindresorhus/pretty-ms` | 17945902 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 106 | date-time | `EvanHahn/HumanizeDuration.js` | 11379851 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 107 | date-time | `ThreeTen/threetenbp` | 7631422 | CANDIDATE_CAPTURED | 211 |
| 108 | date-time | `ThreeTen/threeten-extra` | 6742151 | CANDIDATE_CAPTURED | 384 |
| 109 | date-time | `olebedev/when` | 77456467 | CANDIDATE_CAPTURED | 29 |
| 110 | date-time | `xhit/go-str2duration` | 237726800 | CANDIDATE_CAPTURED | 1 |
| 111 | date-time | `rickb777/date` | 46753215 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 112 | date-time | `rickb777/period` | 454736244 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 113 | date-time | `moment/moment-timezone` | 4268140 | CANDIDATE_CAPTURED | 1128 |
| 114 | date-time | `spencermountain/spacetime` | 82820698 | CANDIDATE_CAPTURED | 376 |
| 115 | date-time | `chronotope/chrono` | 18210201 | CANDIDATE_CAPTURED | 1802 |
| 116 | date-time | `time-rs/time` | 26459635 | CANDIDATE_CAPTURED | 804 |
| 117 | date-time | `chronotope/chrono-tz` | 70352157 | CANDIDATE_CAPTURED | 232 |
| 118 | date-time | `nodatime/nodatime` | 32252455 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 119 | date-time | `briannesbitt/Carbon` | 5724990 | CANDIDATE_CAPTURED | 2835 |
| 120 | date-time | `mojombo/chronic` | 144 | CANDIDATE_CAPTURED | 380 |
| 121 | other | `gofrs/uuid` | 140785428 | CANDIDATE_CAPTURED | 216 |
| 122 | other | `bwmarrin/snowflake` | 59693338 | CANDIDATE_CAPTURED | 64 |
| 123 | other | `patrickmn/go-cache` | 3087541 | CANDIDATE_CAPTURED | 48 |
| 124 | other | `coocood/freecache` | 34795642 | CANDIDATE_CAPTURED | 140 |
| 125 | other | `mongodb/mongo-go-driver` | 81355383 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 126 | other | `lib/pq` | 3698588 | CANDIDATE_CAPTURED | 1316 |
| 127 | other | `gocql/gocql` | 5561238 | CANDIDATE_CAPTURED | 1448 |
| 128 | other | `grafana/loki` | 129717717 | CANDIDATE_CAPTURED | 16375 |
| 129 | other | `open-telemetry/opentelemetry-go` | 187086161 | CANDIDATE_CAPTURED | 8830 |
| 130 | other | `apex/log` | 48392478 | CANDIDATE_CAPTURED | 74 |
| 131 | other | `uber-go/atomic` | 59526988 | CANDIDATE_CAPTURED | 158 |
| 132 | other | `uber-go/fx` | 72056048 | CANDIDATE_CAPTURED | 1257 |
| 133 | other | `golang/glog` | 11440704 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 134 | other | `shirou/gopsutil` | 18906266 | CANDIDATE_CAPTURED | 1319 |
| 135 | other | `dustin/go-humanize` | 3168225 | CANDIDATE_CAPTURED | 153 |
| 136 | other | `bradfitz/gomemcache` | 1968362 | CANDIDATE_CAPTURED | 179 |
| 137 | other | `etcd-io/etcd` | 11225014 | CANDIDATE_CAPTURED | 22326 |
| 138 | other | `hashicorp/consul` | 14125254 | CANDIDATE_CAPTURED | 23820 |
| 139 | other | `coredns/coredns` | 54230994 | CANDIDATE_CAPTURED | 8473 |
| 140 | other | `Masterminds/sprig` | 14605416 | CANDIDATE_CAPTURED | 416 |
| 141 | other | `census-instrumentation/opencensus-go` | 81387692 | CANDIDATE_CAPTURED | 1295 |
| 142 | other | `gopherjs/gopherjs` | 12418999 | CANDIDATE_CAPTURED | 1316 |
| 143 | other | `schollz/progressbar` | 108450241 | CANDIDATE_CAPTURED | 222 |
| 144 | other | `cheggaaa/pb` | 7004897 | CANDIDATE_CAPTURED | 223 |
| 145 | security/privacy | `golang/crypto` | 27522241 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 146 | security/privacy | `ProtonMail/gopenpgp` | 186550423 | CANDIDATE_CAPTURED | 5 |
| 147 | security/privacy | `ProtonMail/go-crypto` | 65798922 | CANDIDATE_CAPTURED | 45 |
| 148 | security/privacy | `cloudflare/cfssl` | 21591001 | CANDIDATE_CAPTURED | 1089 |
| 149 | security/privacy | `letsencrypt/pebble` | 74700504 | CANDIDATE_CAPTURED | 297 |
| 150 | security/privacy | `bettercap/bettercap` | 116576783 | CANDIDATE_CAPTURED | 747 |
| 151 | security/privacy | `projectdiscovery/nuclei` | 252813491 | CANDIDATE_CAPTURED | 7673 |
| 152 | security/privacy | `projectdiscovery/httpx` | 267713284 | CANDIDATE_CAPTURED | 2558 |
| 153 | security/privacy | `quic-go/quic-go` | 55637575 | CANDIDATE_CAPTURED | 5772 |
| 154 | security/privacy | `sigstore/sigstore` | 338633268 | CANDIDATE_CAPTURED | 2352 |
| 155 | security/privacy | `sigstore/rekor` | 272963353 | CANDIDATE_CAPTURED | 2948 |
| 156 | security/privacy | `sigstore/fulcio` | 341596960 | CANDIDATE_CAPTURED | 2419 |
| 157 | security/privacy | `notaryproject/notation` | 257347648 | CANDIDATE_CAPTURED | 1365 |
| 158 | security/privacy | `gorilla/securecookie` | 6051826 | CANDIDATE_CAPTURED | 89 |
| 159 | security/privacy | `alexedwards/argon2id` | 161517669 | CANDIDATE_CAPTURED | 36 |
| 160 | security/privacy | `coreos/go-oidc` | 38275789 | CANDIDATE_CAPTURED | 496 |
| 161 | security/privacy | `dexidp/dex` | 40916314 | CANDIDATE_CAPTURED | 3124 |
| 162 | security/privacy | `keycloak/keycloak` | 11125589 | CANDIDATE_CAPTURED | 52001 |
| 163 | security/privacy | `ory/hydra` | 36071697 | CANDIDATE_CAPTURED | 4113 |
| 164 | security/privacy | `ory/fosite` | 48582772 | CANDIDATE_CAPTURED | 853 |
| 165 | security/privacy | `google/certificate-transparency-go` | 90636971 | CANDIDATE_CAPTURED | 1056 |
| 166 | security/privacy | `mholt/acmez` | 241490489 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 167 | security/privacy | `auth0/go-jwt-middleware` | 27879069 | CANDIDATE_CAPTURED | 406 |
| 168 | security/privacy | `zalando/go-keyring` | 63615252 | CANDIDATE_CAPTURED | 81 |
| 169 | serialization/parsing | `klauspost/compress` | 39468142 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 170 | serialization/parsing | `dsnet/compress` | 44418103 | CANDIDATE_CAPTURED | 62 |
| 171 | serialization/parsing | `mikefarah/yq` | 43225113 | CANDIDATE_CAPTURED | 2819 |
| 172 | serialization/parsing | `itchyny/gojq` | 180954037 | CANDIDATE_CAPTURED | 301 |
| 173 | serialization/parsing | `tdewolff/minify` | 20015012 | CANDIDATE_CAPTURED | 1017 |
| 174 | serialization/parsing | `tdewolff/parse` | 27245611 | CANDIDATE_CAPTURED | 107 |
| 175 | serialization/parsing | `yuin/goldmark` | 183616214 | CANDIDATE_CAPTURED | 571 |
| 176 | serialization/parsing | `gomarkdown/markdown` | 118966310 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 177 | serialization/parsing | `russross/blackfriday` | 1812190 | CANDIDATE_CAPTURED | 440 |
| 178 | serialization/parsing | `pmezard/go-difflib` | 13722766 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 179 | serialization/parsing | `sergi/go-diff` | 7148036 | CANDIDATE_CAPTURED | 69 |
| 180 | serialization/parsing | `andybalholm/cascadia` | 33015820 | CANDIDATE_CAPTURED | 43 |
| 181 | serialization/parsing | `antchfx/htmlquery` | 113114020 | CANDIDATE_CAPTURED | 40 |
| 182 | serialization/parsing | `antchfx/xmlquery` | 113114040 | CANDIDATE_CAPTURED | 108 |
| 183 | serialization/parsing | `antchfx/xpath` | 70380104 | CANDIDATE_CAPTURED | 110 |
| 184 | serialization/parsing | `dlclark/regexp2` | 48867725 | CANDIDATE_CAPTURED | 10 |
| 185 | serialization/parsing | `masterminds/semver` | 43896280 | CANDIDATE_CAPTURED | 156 |
| 186 | serialization/parsing | `hashicorp/go-version` | 18127628 | CANDIDATE_CAPTURED | 106 |
| 187 | serialization/parsing | `coreos/go-semver` | 11676453 | CANDIDATE_CAPTURED | 49 |
| 188 | serialization/parsing | `blang/semver` | 21400970 | CANDIDATE_CAPTURED | 80 |
| 189 | serialization/parsing | `golang/text` | 27522295 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 190 | serialization/parsing | `cockroachdb/apd` | 75918965 | CANDIDATE_CAPTURED | 151 |
| 191 | serialization/parsing | `shopspring/decimal` | 31333618 | CANDIDATE_CAPTURED | 411 |
| 192 | serialization/parsing | `microcosm-cc/bluemonday` | 14570749 | CANDIDATE_CAPTURED | 225 |
| 193 | validation | `envoyproxy/protoc-gen-validate` | 105711679 | CANDIDATE_CAPTURED | 1094 |
| 194 | validation | `stoplightio/spectral` | 144890632 | CANDIDATE_CAPTURED | 2786 |
| 195 | validation | `marshmallow-code/marshmallow` | 14284859 | CANDIDATE_CAPTURED | 3019 |
| 196 | validation | `keleshev/schema` | 5473383 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 197 | validation | `pyeve/cerberus` | 6155413 | CANDIDATE_CAPTURED | 545 |
| 198 | validation | `jquense/yup` | 24349832 | CANDIDATE_CAPTURED | 1578 |
| 199 | validation | `colinhacks/zod` | 245704608 | CANDIDATE_CAPTURED | 4611 |
| 200 | validation | `ianstormtaylor/superstruct` | 111756715 | CANDIDATE_CAPTURED | 1190 |
| 201 | validation | `hibernate/hibernate-validator` | 972205 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 202 | validation | `jakartaee/validation` | 948148 | CANDIDATE_CAPTURED | 345 |
| 203 | validation | `gabriel-vasile/mimetype` | 139405400 | CANDIDATE_CAPTURED | 701 |
| 204 | validation | `h2non/filetype` | 43056808 | CANDIDATE_CAPTURED | 40 |
| 205 | validation | `go-validator/validator` | 19276758 | CANDIDATE_CAPTURED | 103 |
| 206 | validation | `antonmedv/expr` | 140958903 | CANDIDATE_CAPTURED | 895 |
| 207 | validation | `ajv-validator/ajv-formats` | 281084700 | CANDIDATE_CAPTURED | 68 |
| 208 | validation | `dequelabs/axe-core` | 37205440 | CANDIDATE_CAPTURED | 5315 |
| 209 | validation | `go-openapi/validate` | 56451112 | CANDIDATE_CAPTURED | 114 |
| 210 | validation | `getkin/kin-openapi` | 94029207 | CANDIDATE_CAPTURED | 369 |
| 211 | validation | `google/cel-spec` | 102390943 | CANDIDATE_CAPTURED | 149 |
| 212 | validation | `gookit/filter` | 150399806 | NO_CANDIDATE | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS |
| 213 | validation | `fge/json-schema-validator` | 1963085 | CANDIDATE_CAPTURED | 350 |
| 214 | validation | `Keats/validator` | 77428506 | CANDIDATE_CAPTURED | 360 |
| 215 | validation | `python-jsonschema/check-jsonschema` | 327808600 | CANDIDATE_CAPTURED | 574 |
| 216 | validation | `ajv-validator/ajv-keywords` | 60477053 | CANDIDATE_CAPTURED | 99 |
