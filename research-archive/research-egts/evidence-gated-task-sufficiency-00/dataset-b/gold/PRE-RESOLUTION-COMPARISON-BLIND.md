# Dataset B B-original Pre-Resolution Comparison (adjudicator-1 vs adjudicator-2-blind)

```text
exact class agreement : 112/186 (0.6022)
cohen's kappa         : 0.41643347748664467
detailed agreement    : 0/186
valid-obligation-count disagreement : 53/186
disagreement records  : 186
```

## Class counts

| adjudicator | A | B | C | D |
|---|---:|---:|---:|---:|
| adjudicator-1 | 82 | 96 | 8 | 0 |
| adjudicator-2-blind | 49 | 67 | 70 | 0 |

## Disagreement records

| workload | issue | adj-1 | adj-2-blind | valid count 1 | valid count 2 | dimensions |
|---|---|---|---|---|---|---|
| B001 | `gorilla/mux#781` | B | B | 1 | 1 | candidate_obligations |
| B002 | `gorilla/handlers#253` | B | B | 1 | 1 | candidate_obligations |
| B003 | `connectrpc/connect-go#924` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B004 | `twitchtv/twirp#330` | A | A | 0 | 0 | candidate_obligations |
| B005 | `go-kratos/kratos#3868` | B | B | 1 | 1 | candidate_obligations |
| B006 | `juju/errors#64` | A | C | 0 | 13 | class, candidate_obligations, gate_states, valid_obligation_count |
| B007 | `joomcode/errorx#40` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B008 | `grpc-ecosystem/go-grpc-middleware#704` | A | A | 0 | 0 | candidate_obligations |
| B009 | `go-openapi/runtime#53` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B010 | `kataras/iris#2604` | A | A | 0 | 0 | candidate_obligations |
| B011 | `gobuffalo/buffalo#2320` | A | B | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B012 | `beego/beego#5911` | A | A | 0 | 0 | candidate_obligations |
| B013 | `go-swagger/go-swagger#3275` | A | A | 0 | 0 | candidate_obligations |
| B014 | `oapi-codegen/oapi-codegen#2536` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B015 | `tokio-rs/axum#3846` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B016 | `actix/actix-web#4188` | C | C | 3 | 2 | candidate_obligations, gate_states, valid_obligation_count |
| B017 | `expressjs/express#7350` | B | B | 1 | 1 | candidate_obligations |
| B018 | `fastify/fastify#6043` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B019 | `koajs/koa#1973` | B | C | 1 | 1 | class, gate_states |
| B020 | `eclipse-ee4j/jersey#6101` | B | B | 1 | 2 | candidate_obligations, gate_states, valid_obligation_count |
| B021 | `spring-projects/spring-boot#51367` | B | B | 1 | 1 | candidate_obligations |
| B022 | `cli/cli#14214` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B023 | `helm/helm#32529` | C | C | 1 | 3 | candidate_obligations, gate_states, valid_obligation_count |
| B024 | `argoproj/argo-cd#29349` | B | C | 1 | 2 | class, candidate_obligations, gate_states, valid_obligation_count |
| B025 | `hashicorp/packer#13687` | A | A | 0 | 0 | candidate_obligations |
| B026 | `podman-container-tools/buildah#7037` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B027 | `podman-container-tools/skopeo#2793` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B028 | `evanw/esbuild#4520` | B | B | 1 | 1 | candidate_obligations |
| B029 | `swc-project/swc#11468` | C | C | 1 | 1 | gate_states |
| B030 | `rhysd/actionlint#609` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B031 | `renovatebot/renovate#45421` | C | C | 1 | 2 | candidate_obligations, gate_states, valid_obligation_count |
| B032 | `gohugoio/hugo#15237` | B | B | 1 | 2 | candidate_obligations, gate_states, valid_obligation_count |
| B033 | `dominikh/go-tools#1694` | A | B | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B034 | `mvdan/gofumpt#225` | A | A | 0 | 0 | candidate_obligations |
| B035 | `psf/black#5328` | B | B | 1 | 1 | candidate_obligations |
| B036 | `astral-sh/ruff#27979` | B | B | 1 | 1 | candidate_obligations |
| B037 | `prettier/prettier#19847` | B | B | 1 | 1 | candidate_obligations |
| B038 | `biomejs/biome#11496` | B | B | 1 | 1 | candidate_obligations |
| B039 | `bitfield/script#236` | A | C | 0 | 2 | class, candidate_obligations, gate_states, valid_obligation_count |
| B040 | `google/pprof#789` | B | B | 1 | 1 | candidate_obligations |
| B041 | `google/gops#253` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B042 | `uber-go/automaxprocs#98` | A | B | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B043 | `docker/cli#7226` | B | B | 1 | 2 | candidate_obligations, gate_states, valid_obligation_count |
| B044 | `bazelbuild/bazel#30800` | A | A | 0 | 0 | candidate_obligations |
| B045 | `kubernetes/kubernetes#141542` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B046 | `creasty/defaults#61` | A | A | 0 | 0 | candidate_obligations |
| B047 | `go-ini/ini#390` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B048 | `go-gcfg/gcfg#22` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B049 | `zclconf/go-cty#90` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B050 | `kubernetes-sigs/yaml#45` | A | A | 0 | 0 | candidate_obligations |
| B051 | `ghodss/yaml#84` | A | A | 0 | 0 | candidate_obligations |
| B052 | `google/go-jsonnet#786` | A | A | 0 | 0 | candidate_obligations |
| B053 | `jessevdk/go-flags#149` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B054 | `alecthomas/kingpin#90` | A | C | 0 | 8 | class, candidate_obligations, gate_states, valid_obligation_count |
| B055 | `namsral/flag#38` | B | A | 1 | 0 | class, candidate_obligations, gate_states, valid_obligation_count |
| B056 | `mitchellh/go-homedir#30` | B | B | 1 | 1 | candidate_obligations |
| B057 | `peterbourgon/ff#158` | A | A | 0 | 0 | candidate_obligations |
| B058 | `a8m/envsubst#70` | A | A | 0 | 0 | candidate_obligations |
| B059 | `toml-lang/toml#562` | B | B | 1 | 1 | candidate_obligations |
| B060 | `json5/json5#363` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B061 | `adrg/xdg#120` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B062 | `golobby/container#57` | B | B | 1 | 1 | candidate_obligations |
| B063 | `gobwas/glob#3` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B064 | `mattn/go-zglob#49` | A | A | 0 | 0 | candidate_obligations |
| B065 | `hashicorp/go-envparse#13` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B066 | `golobby/config#46` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B067 | `deckarep/golang-set#182` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B068 | `ef-ds/deque#10` | A | A | 0 | 0 | candidate_obligations |
| B069 | `spaolacci/murmur3#36` | A | A | 0 | 0 | candidate_obligations |
| B070 | `cespare/xxhash#78` | A | A | 0 | 0 | candidate_obligations |
| B071 | `dgryski/go-farm#20` | A | B | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B072 | `networkx/networkx#8829` | B | B | 1 | 3 | candidate_obligations, gate_states, valid_obligation_count |
| B073 | `armon/go-radix#27` | B | A | 1 | 0 | class, candidate_obligations, gate_states, valid_obligation_count |
| B074 | `gonum/gonum#2096` | A | A | 0 | 0 | candidate_obligations |
| B075 | `js-sdsl/js-sdsl#150` | A | C | 0 | 6 | class, candidate_obligations, gate_states, valid_obligation_count |
| B076 | `vigna/fastutil#380` | B | C | 1 | 2 | class, candidate_obligations, gate_states, valid_obligation_count |
| B077 | `jgrapht/jgrapht#1010` | A | B | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B078 | `google/guava#8617` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B079 | `carrotsearch/hppc#26` | C | C | 1 | 1 | candidate_obligations, gate_states |
| B080 | `eclipse-collections/eclipse-collections#1516` | B | B | 1 | 1 | candidate_obligations |
| B081 | `hashicorp/go-immutable-radix#50` | A | A | 0 | 0 | candidate_obligations |
| B082 | `hashicorp/golang-lru#230` | B | B | 1 | 1 | candidate_obligations |
| B083 | `allegro/bigcache#411` | A | A | 0 | 0 | candidate_obligations |
| B084 | `fitnr/convertdate#60` | B | B | 1 | 1 | candidate_obligations |
| B085 | `benbjohnson/clock#57` | A | A | 0 | 0 | candidate_obligations |
| B086 | `adamchainz/time-machine#558` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B087 | `spulec/freezegun#535` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B088 | `bear/parsedatetime#215` | A | A | 0 | 0 | candidate_obligations |
| B089 | `pallets-eco/croniter#259` | B | B | 1 | 1 | candidate_obligations |
| B090 | `vercel/ms#291` | B | B | 1 | 1 | candidate_obligations |
| B091 | `ThreeTen/threetenbp#211` | B | B | 1 | 1 | candidate_obligations |
| B092 | `ThreeTen/threeten-extra#384` | A | A | 0 | 0 | candidate_obligations |
| B093 | `olebedev/when#29` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B094 | `xhit/go-str2duration#1` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B095 | `moment/moment-timezone#1128` | B | B | 1 | 1 | candidate_obligations |
| B096 | `spencermountain/spacetime#376` | B | B | 1 | 1 | candidate_obligations |
| B097 | `chronotope/chrono#1802` | B | C | 3 | 5 | class, candidate_obligations, gate_states, valid_obligation_count |
| B098 | `time-rs/time#804` | A | A | 0 | 0 | candidate_obligations |
| B099 | `chronotope/chrono-tz#232` | B | B | 1 | 1 | candidate_obligations |
| B100 | `briannesbitt/Carbon#2835` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B101 | `mojombo/chronic#380` | B | B | 1 | 1 | candidate_obligations |
| B102 | `gofrs/uuid#216` | B | B | 1 | 1 | candidate_obligations |
| B103 | `bwmarrin/snowflake#64` | A | A | 0 | 0 | candidate_obligations |
| B104 | `patrickmn/go-cache#48` | A | A | 0 | 0 | candidate_obligations |
| B105 | `coocood/freecache#140` | A | A | 0 | 0 | candidate_obligations |
| B106 | `lib/pq#1316` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B107 | `apache/cassandra-gocql-driver#1448` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B108 | `grafana/loki#16375` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B109 | `open-telemetry/opentelemetry-go#8830` | B | B | 1 | 1 | candidate_obligations |
| B110 | `apex/log#74` | A | A | 0 | 0 | candidate_obligations |
| B111 | `uber-go/atomic#158` | A | A | 0 | 0 | candidate_obligations |
| B112 | `uber-go/fx#1257` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B113 | `shirou/gopsutil#1319` | B | C | 1 | 2 | class, candidate_obligations, gate_states, valid_obligation_count |
| B114 | `dustin/go-humanize#153` | B | B | 1 | 1 | candidate_obligations |
| B115 | `bradfitz/gomemcache#179` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B116 | `etcd-io/etcd#22326` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B117 | `hashicorp/consul#23820` | A | A | 0 | 0 | candidate_obligations |
| B118 | `coredns/coredns#8473` | B | B | 1 | 1 | candidate_obligations |
| B119 | `Masterminds/sprig#416` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B120 | `census-instrumentation/opencensus-go#1295` | B | B | 1 | 1 | candidate_obligations |
| B121 | `gopherjs/gopherjs#1316` | A | B | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B122 | `schollz/progressbar#222` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B123 | `cheggaaa/pb#223` | B | B | 1 | 1 | candidate_obligations |
| B124 | `ProtonMail/gopenpgp#5` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B125 | `ProtonMail/go-crypto#45` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B126 | `cloudflare/cfssl#1089` | A | A | 0 | 0 | candidate_obligations |
| B127 | `letsencrypt/pebble#297` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B128 | `bettercap/bettercap#747` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B129 | `projectdiscovery/nuclei#7673` | B | B | 1 | 1 | candidate_obligations |
| B130 | `projectdiscovery/httpx#2558` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B131 | `quic-go/quic-go#5772` | C | C | 1 | 1 | candidate_obligations, gate_states |
| B132 | `sigstore/sigstore#2352` | C | C | 1 | 1 | candidate_obligations, gate_states |
| B133 | `sigstore/rekor#2948` | A | A | 0 | 0 | candidate_obligations |
| B134 | `sigstore/fulcio#2419` | B | B | 1 | 1 | candidate_obligations |
| B135 | `notaryproject/notation#1365` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B136 | `gorilla/securecookie#89` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B137 | `alexedwards/argon2id#36` | B | B | 1 | 1 | candidate_obligations |
| B138 | `coreos/go-oidc#496` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B139 | `dexidp/dex#3124` | B | B | 1 | 1 | candidate_obligations |
| B140 | `keycloak/keycloak#52001` | B | B | 1 | 1 | candidate_obligations |
| B141 | `ory/hydra#4113` | A | A | 0 | 0 | candidate_obligations |
| B142 | `ory/fosite#853` | B | B | 1 | 1 | candidate_obligations |
| B143 | `google/certificate-transparency-go#1056` | A | A | 0 | 0 | candidate_obligations |
| B144 | `auth0/go-jwt-middleware#406` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B145 | `zalando/go-keyring#81` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B146 | `dsnet/compress#62` | A | A | 0 | 0 | candidate_obligations |
| B147 | `mikefarah/yq#2819` | B | B | 1 | 1 | candidate_obligations |
| B148 | `itchyny/gojq#301` | A | A | 0 | 0 | candidate_obligations |
| B149 | `tdewolff/minify#1017` | A | A | 0 | 0 | candidate_obligations |
| B150 | `tdewolff/parse#107` | B | A | 1 | 0 | class, candidate_obligations, gate_states, valid_obligation_count |
| B151 | `yuin/goldmark#571` | B | B | 1 | 1 | candidate_obligations |
| B152 | `russross/blackfriday#440` | B | B | 1 | 1 | candidate_obligations |
| B153 | `sergi/go-diff#69` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B154 | `andybalholm/cascadia#43` | B | B | 1 | 1 | candidate_obligations |
| B155 | `antchfx/htmlquery#40` | B | B | 1 | 1 | candidate_obligations |
| B156 | `antchfx/xmlquery#108` | B | B | 1 | 1 | candidate_obligations |
| B157 | `antchfx/xpath#110` | A | A | 0 | 0 | candidate_obligations |
| B158 | `dlclark/regexp2#10` | A | A | 0 | 0 | candidate_obligations |
| B159 | `Masterminds/semver#156` | B | B | 1 | 1 | candidate_obligations |
| B160 | `hashicorp/go-version#106` | B | B | 1 | 1 | candidate_obligations |
| B161 | `coreos/go-semver#49` | B | B | 1 | 1 | candidate_obligations |
| B162 | `blang/semver#80` | B | B | 1 | 1 | candidate_obligations |
| B163 | `cockroachdb/apd#151` | B | B | 1 | 1 | candidate_obligations |
| B164 | `shopspring/decimal#411` | B | B | 1 | 1 | candidate_obligations |
| B165 | `microcosm-cc/bluemonday#225` | A | A | 0 | 0 | candidate_obligations |
| B166 | `bufbuild/protoc-gen-validate#1094` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B167 | `stoplightio/spectral#2786` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B168 | `marshmallow-code/marshmallow#3019` | B | B | 1 | 1 | candidate_obligations |
| B169 | `pyeve/cerberus#545` | B | B | 1 | 1 | candidate_obligations |
| B170 | `jquense/yup#1578` | B | B | 1 | 1 | candidate_obligations |
| B171 | `colinhacks/zod#4611` | A | A | 0 | 0 | candidate_obligations |
| B172 | `ianstormtaylor/superstruct#1190` | B | B | 1 | 1 | candidate_obligations |
| B173 | `jakartaee/validation#345` | A | C | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B174 | `gabriel-vasile/mimetype#701` | B | B | 1 | 1 | candidate_obligations |
| B175 | `h2non/filetype#40` | A | A | 0 | 0 | candidate_obligations |
| B176 | `go-validator/validator#103` | A | B | 0 | 1 | class, candidate_obligations, gate_states, valid_obligation_count |
| B177 | `expr-lang/expr#895` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B178 | `ajv-validator/ajv-formats#68` | B | C | 1 | 2 | class, candidate_obligations, gate_states, valid_obligation_count |
| B179 | `dequelabs/axe-core#5315` | B | B | 1 | 1 | candidate_obligations |
| B180 | `go-openapi/validate#114` | A | A | 0 | 0 | candidate_obligations |
| B181 | `getkin/kin-openapi#369` | A | A | 0 | 0 | candidate_obligations |
| B182 | `cel-expr/cel-spec#149` | A | C | 0 | 3 | class, candidate_obligations, gate_states, valid_obligation_count |
| B183 | `java-json-tools/json-schema-validator#350` | B | B | 1 | 1 | candidate_obligations |
| B184 | `Keats/validator#360` | C | A | 1 | 0 | class, candidate_obligations, gate_states, valid_obligation_count |
| B185 | `python-jsonschema/check-jsonschema#574` | B | C | 1 | 1 | class, candidate_obligations, gate_states |
| B186 | `ajv-validator/ajv-keywords#99` | B | B | 1 | 1 | candidate_obligations |
