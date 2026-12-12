# Dataset A Candidate Manifest

> Mechanical metadata only; semantic contents interpreted: NO.

| source | domain order | repository identity | result | issue metadata | base commit / reason | captured |
|---|---:|---|---|---|---|---|
| C001 | 1 | bytedance/sonic (`370557198`) | ELIGIBLE | #884 — Unmarshal to float32 yields different output than encoding/json | `388df2d3cca66e8182828a50ba769d60ddf576ce` | YES |
| C002 | 2 | tidwall/sjson (`71305027`) | ELIGIBLE | #94 — [Feature] Helper methods for complex json traversal | `b92416832eacdd03151a4c7a6cdd8238a68ce56a` | YES |
| C003 | 3 | segmentio/encoding (`225696514`) | ELIGIBLE | #120 — Proposal: ability to marshal with flags | `886f222e9816bbffb7304d27a45ba91d7586861b` | YES |
| C004 | 4 | vmihailenco/msgpack (`6417158`) | ELIGIBLE | #327 — [decode] regression from v4: `invalid code=d3 decoding string/bytes length` on complex nested structure | `6816caa2c2b3c29effb42b414cf541fd26cabd94` | YES |
| C005 | 5 | mholt/archiver (`55814200`) | ELIGIBLE | #432 — Encryption and decryption | `e53ee3cbf86d474603b38b5124c47a0454271386` | YES |
| C006 | 6 | bufbuild/protocompile (`523767396`) | ELIGIBLE | #756 — internal/ext/synctestx: Hammer misuses sync.WaitGroup, so the thundering herd can silently not happen | `caf54d45c839a0d3171b2adf9d22617ff8d92c33` | YES |
| C007 | 7 | emicklei/proto (`80157540`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C008 | 8 | ulikunitz/xz (`23000858`) | ELIGIBLE | #42 — missing match limit, was "lzip" | `fdaf408660c3ee2ba62ce0b356b39fdf9f7942e4` | YES |
| C009 | 9 | google/flatbuffers (`19953044`) | ELIGIBLE | #8957 — Heap Buffer Overflow/SIGSEGV in flatc via Unvalidated vtable_offset in Binary Headers | `292870612c9d5dde9d88b1fa5803444dbf15333f` | YES |
| C010 | 10 | pelletier/go-toml (`8393979`) | ELIGIBLE | #980 — Support Automatic Multiline String Encoding for Strings Containing \n in Arrays | `923b2ab4787c6297011a37d73c4e0ca1a051747d` | YES |
| C011 | 11 | minio/simdjson-go (`239568408`) | ELIGIBLE | #95 — New simd package | `20f0d8f7fb4b83073553b8e6ae82e3cb9700c92b` | YES |
| C012 | 12 | goccy/go-yaml (`213852395`) | ELIGIBLE | #922 — Support custom (un)marshaler interfaces | `edee2f91616c6d73112a13e7c0dbde72ce938877` | YES |
| C013 | 1 | qri-io/jsonschema (`117295809`) | ELIGIBLE | #80 — Implementation is not thread safe | `69ae5676fe80a881c15b83fb4ce6bead855d07fd` | YES |
| C014 | 2 | swaggest/jsonschema-go (`223887579`) | ELIGIBLE | #136 — int point enum bug | `a79ab04d29f161354edcafdf474ab2ed11f72adf` | YES |
| C015 | 3 | invopop/jsonschema (`458653303`) | ELIGIBLE | #151 — schema.Type should be string or []string | `a4467074499db5797e8aa5c6da052c69bbba9127` | YES |
| C016 | 4 | cel-expr/cel-go (`124602093`) | ELIGIBLE | #366 — Allow modifying the AST in Parse time | `a2acd9557b7d82187a596533b41702807f4f7b7b` | YES |
| C017 | 5 | open-policy-agent/opa (`48714685`) | ELIGIBLE | #9067 — Compiler panic when shadowed root document is called in rule body | `7d26c3f6f23f6c282594ba743aa72430243d77ce` | YES |
| C018 | 6 | hapijs/joi (`5830987`) | ELIGIBLE | #3112 — `Joi.date().default('now')` does not produce current time | `f4e97e06e9b0e8907909ed9d273589f1127ddcb0` | YES |
| C019 | 7 | express-validator/express-validator (`2518028`) | ELIGIBLE | #636 — Skip request handler and directly pass error to first error handler | `3d81ea86988c6b3f4fafcd90f64ac5cbb4bddfc5` | YES |
| C020 | 8 | python-jsonschema/jsonschema (`3072629`) | ELIGIBLE | #1328 — The return of `__iter__()` and `__contains__()` change after accessing of an index with no error | `e608654f8fd2a347fb2bc94dfae37b04b574268e` | YES |
| C021 | 9 | pydantic/pydantic (`90194616`) | ELIGIBLE | #13617 — Cannot create `defauldict` field with `dict` value type | `a20d9573dd19cc0ac5034a0801fecaf6e271e3bf` | YES |
| C022 | 10 | python-validators/validators (`13642984`) | ELIGIBLE | #442 — Top-level domain names are rejected erroneously by both hostname() and domain() | `9bc7e82f7bf0fb3990eb287e11323fb6ca1c87cf` | YES |
| C023 | 11 | alecthomas/voluptuous (`776374`) | ELIGIBLE | #408 — export/generate json schema | `f5e64dd7e26fb2de0ca4baec42c426c60cb061c2` | YES |
| C024 | 12 | networknt/json-schema-validator (`68291529`) | ELIGIBLE | #1276 — Exponential validation cost: (schema node, instance node) pairs re-evaluated once per evaluation path | `285170f885ea78c81a81659c1ecb7292c710aaa0` | YES |
| C025 | 1 | lestrrat-go/jwx (`45516769`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C026 | 2 | cloudflare/circl (`147963112`) | ELIGIBLE | #314 — hpke: investigate bidirectional encryption mode  | `15f39042039a5d953aa3d11650576df0fcd0ecfd` | YES |
| C027 | 3 | smallstep/certificates (`155658556`) | ELIGIBLE | #2731 — Add --kty and --crv/--curve support to 'step ssh rekey' | `afa2e3d6d26758e9803ee2cf74cc71dfbcd1a0bd` | YES |
| C028 | 4 | letsencrypt/boulder (`28283593`) | ELIGIBLE | #4620 — Support for FQDNs under .onion | `d9d3be3d2a2e27ece8f634e5be71df71167e8d15` | YES |
| C029 | 5 | sigstore/cosign (`335952417`) | ELIGIBLE | #5039 — Allow command-layer library consumers to provide per-invocation UI streams | `83d9ec8f4bdb25d680c2331528503cd85888868f` | YES |
| C030 | 6 | google/go-tpm (`22929140`) | ELIGIBLE | #259 — TPM sniffing attacks and session encryption | `b3942ee5b15a7bd19e6419d5903e6e64fbb3d4ba` | YES |
| C031 | 7 | hashicorp/vault (`31288958`) | ELIGIBLE | #32092 — api: support client-side CRL validation of the Vault server's TLS certificate | `2beda6097e3409b0ffc56c4bd23965daa661a112` | YES |
| C032 | 8 | FiloSottile/age (`187403699`) | ELIGIBLE | #731 — GO-2026-5018 / CVE-2026-39829: golang.org/x/crypto SSH DoS is reachable in age, no fix released yet | `706dfc1e799a03443ae46023502bd88d4e9e324f` | YES |
| C033 | 9 | FiloSottile/mkcert (`138547797`) | ELIGIBLE | #104 — Windows10 Professional 64-bit can not install CA certificate | `5ea72c377dae5266b6a2c2cc4f173edcd2a59347` | YES |
| C034 | 10 | gorilla/sessions (`6051821`) | ELIGIBLE | #288 — [BUG] Panic if store.New returns an error | `bb4cd60c952a9ce48ea0dc6cc7b282ff79c38263` | YES |
| C035 | 11 | alexedwards/scs (`65221515`) | ELIGIBLE | #267 — ContextKey cannot be set manually as its type is unexported | `209de6e426de9259665975ce16b91331d228f052` | YES |
| C036 | 12 | zmap/zcrypto (`83994462`) | ELIGIBLE | #256 — Zcrypto does not parse a authorityKeyId with value "0." | `4bcf4a972aee776d1097365229de6939d21402ce` | YES |
| C037 | 1 | hako/durafmt (`59328422`) | ELIGIBLE | #32 — support for shorthand, no spaces | `5c1018a4e16b9db6718f25e524de025b1fc67303` | YES |
| C038 | 2 | arrow-py/arrow (`6750871`) | ELIGIBLE | #1294 — Timezone parsing accepts invalid values | `2224255c4acc594d734cef0bbc83360452a67983` | YES |
| C039 | 3 | python-pendulum/pendulum (`62095504`) | ELIGIBLE | #917 — `parse_dt` method that specifically returns a DateTime | `0e9299108fc691cf993db31bd4d136b75a86079e` | YES |
| C040 | 4 | scrapinghub/dateparser (`27086567`) | ELIGIBLE | #1291 — Getting KeyError issues | `b7bb1a5212162b9b78d82eb9bd0f32dfd1d411f3` | YES |
| C041 | 5 | kennethreitz/maya (`76606572`) | ELIGIBLE | #156 — Equality Comparison (and Others) Disregard Microseconds | `ed5d72b34c3b24ede290b0278c8e1d16e3bec080` | YES |
| C042 | 6 | date-fns/date-fns (`24841635`) | ELIGIBLE | #4284 — `addDays` produces an unexpected date when `amount` is a string | `4098115cf705e3af7f663d8e5b0686e39a9f478a` | YES |
| C043 | 7 | iamkun/dayjs (`128907699`) | ELIGIBLE | #1119 — Timezone plugin different output | `fe90bb6944f2ff1969ca975954d303b449dfa95b` | YES |
| C044 | 8 | wanasit/chrono (`5297944`) | ELIGIBLE | #609 — Time strings incorrectly parsed as separate Dates | `a5c52cfcdca88c308be53d4268b12b22d4d29581` | YES |
| C045 | 9 | moment/luxon (`47118129`) | ELIGIBLE | #1774 — Proposal: Modernize the landing page and docs UI | `6b4f7fea97e983ce84cf08c2e24aab6ab5c37478` | YES |
| C046 | 10 | JodaOrg/joda-time (`1756350`) | ELIGIBLE | #90 — Constructing a period from partials fails when partial is a [dayOfYear = 366] | `ade422e9211bf23c276ff135822e3325693160b8` | YES |
| C047 | 11 | moment/moment (`1424470`) | ELIGIBLE | #5622 — YYYYMM not part of iso spec | `1811de9d3e2040cc64882b50eaf9e05b4025b465` | YES |
| C048 | 12 | MenoData/Time4J (`11652141`) | ELIGIBLE | #920 — Multiple relative times and day after tomorrow/day before yesterday in PrettyTime | `e4ac9ca4894af9b1093002e6394a2f2fd3663002` | YES |
| C049 | 1 | bits-and-blooms/bloom (`1780633`) | ELIGIBLE | #106 — Double the size | `f6bd22605eef3d921f90360fbefa1d1f6ce853f2` | YES |
| C050 | 2 | bits-and-blooms/bitset (`1731413`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C051 | 3 | google/btree (`22479136`) | ELIGIBLE | #62 — BTreeG: consider using a generic type for the key | `aeba20f7a1e1315badec4eca4fdc9f754f5f880a` | YES |
| C052 | 4 | tidwall/btree (`59523321`) | ELIGIBLE | #58 — future Go standard mapping APIs | `a72b8ecd33e49c5eff449d3046a5f47a77b21b01` | YES |
| C053 | 5 | yourbasic/graph (`89629521`) | ELIGIBLE | #12 — Detect cycles | `8ecfec1c28696321a89068ad0d058846552b5dc2` | YES |
| C054 | 6 | iancoleman/orderedmap (`83511806`) | ELIGIBLE | #37 — yaml | `01810fd7f1123a3e2e52a7320d5eb49215ca2474` | YES |
| C055 | 7 | elliotchance/orderedmap (`221787679`) | ELIGIBLE | #59 — [feature] Have a `swapIndices(from,to)` method | `9d80274286972e4b495b38de2923a4d5f9758c8d` | YES |
| C056 | 8 | huandu/skiplist (`4111775`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C057 | 9 | zyedidia/generic (`438518303`) | ELIGIBLE | #54 — Support for sorting elements in descending order in AVL tree | `98022f93823f04bab6eeb0840af421268c9a2e59` | YES |
| C058 | 10 | HdrHistogram/hdrhistogram-go (`21802784`) | ELIGIBLE | #49 — panic: runtime error: index out of range | `494271c4c016b36c8cee88480288f33b419cf7b0` | YES |
| C059 | 11 | grantjenks/python-sortedcontainers (`17144859`) | ELIGIBLE | #252 — Offer to help with maintenance | `3ac358631f58c1347f1d6d2d92784117db0f38ed` | YES |
| C060 | 12 | dgraph-io/ristretto (`170366344`) | ELIGIBLE | #485 — Allow controlling whether a cache hit is counted as hit or miss based on the contents of the cached value | `25534dc98b72827909f24464c5c6be6c768c0aa5` | YES |
| C061 | 1 | bufbuild/buf (`212465715`) | ELIGIBLE | #4629 — Avoid having to pass `--http2-prior-knowledge` for every `http` URL | `413e42aeaa296f19990f5aeae4ce08d6a30f6fe1` | YES |
| C062 | 2 | google/go-containerregistry (`125253663`) | ELIGIBLE | #2376 — crane: allow empty label values | `e8b2b9e51df688279dcd9fe4f14715184b425d9d` | YES |
| C063 | 3 | ko-build/ko (`177010499`) | ELIGIBLE | #791 — Move to github.com/ko-build | `6bda5508996591110959c0d68c6013d120e0ae23` | YES |
| C064 | 4 | goreleaser/nfpm (`116259506`) | ELIGIBLE | #1123 — archlinux: the `optdepend` info was not generated | `9215c15b82fb843e047a7685a2c45df45a7fcb62` | YES |
| C065 | 5 | reviewdog/reviewdog (`71133469`) | ELIGIBLE | #991 — Add extra exit code for internal reviewdog errors | `2a65870d2b289b02c4b8b9588b42ecebd7b0ef1f` | YES |
| C066 | 6 | mvdan/sh (`49766020`) | ELIGIBLE | #813 — syntax: make BinaryNextLine also apply to binary test and arithmetic expressions | `e0682cacf774fe92a2b87c3d0d98cd0e9ee8db14` | YES |
| C067 | 7 | magefile/mage (`104261253`) | ELIGIBLE | #558 — Bug: mage tab completion breaks for namespaced targets (zsh) | `0953947c1673fd745a51c032aadeb3c63f9f3368` | YES |
| C068 | 8 | urfave/cli (`11393110`) | ELIGIBLE | #2372 — cmd.Hidden is not recursive | `f980ca84bf6559aa0571b213534b4d3b8d37f5d2` | YES |
| C069 | 9 | alecthomas/kong (`128887107`) | ELIGIBLE | #255 — Xor is ignored with positional arguments | `7533b11d0669e164d6a73834e219fa8c759f27f6` | YES |
| C070 | 10 | charmbracelet/bubbletea (`233130089`) | ELIGIBLE | #1698 — Tinygo support | `640d8793966c506842bb31af23bdb9c672fae3ab` | YES |
| C071 | 11 | caarlos0/env (`39808208`) | ELIGIBLE | #273 — Proposal: Default values already set in the passed struct pointer should be respected | `4f6bb22b03e366362642bc1b1b2bb8ba5b5786ef` | YES |
| C072 | 12 | buildpacks/pack (`138544269`) | ELIGIBLE | #2680 — CVE(s) found | `8210eb15f191cad25a3f7745618417270ec07709` | YES |
| C073 | 1 | joho/godotenv (`11759482`) | ELIGIBLE | #285 — BUG parsing escape of double quote - adding more slash | `97a2850142438b3c357c1d3439e325181afdcc1d` | YES |
| C074 | 2 | joeshaw/envdecode (`18221681`) | ELIGIBLE | #29 — Feature Request: Consider feature/capability to allow sourcing from file(s) in addition to getenv() | `099f1fc765bda57815221df48c4f00d1faa4dcd7` | YES |
| C075 | 3 | sethvargo/go-envconfig (`269495508`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C076 | 4 | spf13/cast (`18413405`) | ELIGIBLE | #356 — Out-of-range numeric conversions silently wrap instead of erroring (ToInt64E(uint64max) == -1) | `6fd6afdc9df068c662e923a7c3ad04fda4647121` | YES |
| C077 | 5 | gookit/config (`140065565`) | ELIGIBLE | #189 — Support alternative syntax for defining default values for environment variables | `b8d62ce3208dcb9e06955b77dffeddf2cc5dff8e` | YES |
| C078 | 6 | darccio/mergo (`8715072`) | ELIGIBLE | #303 — Improve test coverage: untested branches | `75a027744283a13e1fdf365cd4dd32bff7da2912` | YES |
| C079 | 7 | magiconair/properties (`15127266`) | ELIGIBLE | #68 — Bugs LoadFile will lose the first '\' when config file's value is '\1\n\t%p\t%r\t%u\t%d\t%t\t%e\t%T\t%S\t%U\t%E\t\t' | `c9a06e8f8f0164e4e16c0d5c4793cbed4ac90264` | YES |
| C080 | 8 | mcuadros/go-defaults (`15886736`) | ELIGIBLE | #19 — Fixed a problem where default: "1000000000" in time.Duration was equal to "0". | `38926db54f79492f7454d8e240f91c02e0ae695c` | YES |
| C081 | 9 | subosito/gotenv (`12406004`) | ELIGIBLE | #31 — FAIL: TestScanner | `4a039c34bd6b9e1a4de1cd35547ff013943282e2` | YES |
| C082 | 10 | hashicorp/hcl (`22485114`) | ELIGIBLE | #788 — Raw Strings | `bd45ab812938ce6c68eaa0e53684598e2de665b8` | YES |
| C083 | 11 | naoina/toml (`24552548`) | ELIGIBLE | #36 — Support AST manipulation | `ac014c6b6502388d89a85552b7208b8da7cfe104` | YES |
| C084 | 12 | fatih/structs (`22284914`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C085 | 1 | julienschmidt/httprouter (`14956897`) | ELIGIBLE | #311 — bug: should not redirect if target location not exists | `8c9f31f047a304abedb5614d4a18a843cd5f4a40` | YES |
| C086 | 2 | grpc/grpc-go (`27729907`) | ELIGIBLE | #9313 — server: cancellation before send compressor setup is reported as Internal | `44332dbf87932fadad92acbf032780f0e41c5243` | YES |
| C087 | 3 | gofiber/fiber (`234231371`) | ELIGIBLE | #4605 — Align with fasthttp: adopt existing helpers, propose upstream exports and documentation asks | `a105acad6c1e4576a77f01e02973f67e962bb58d` | YES |
| C088 | 4 | zeromicro/go-zero (`285864199`) | ELIGIBLE | #5515 — Incorrect datetime value for column of type time.Time when inserted by BulkInserter | `f59a1cb0de27f5c1c6d164cbe16db6257ace1e9d` | YES |
| C089 | 5 | grpc-ecosystem/grpc-gateway (`33352201`) | ELIGIBLE | #5326 — v2.26.2 breaks grpc-websocket-proxy | `07d1fd37816efd5efb1f657c68e89de453dbe46b` | YES |
| C090 | 6 | swaggo/swag (`93928882`) | ELIGIBLE | #1913 — v2: x-name is a tab too far for API Operation | `10f006f392f241444a0903b455111136f0385fbf` | YES |
| C091 | 7 | hashicorp/go-retryablehttp (`47565506`) | ELIGIBLE | #201 — Retrying on UnknownAuthorityError | `571a88bc9c3b7c64575f0e9b0f646af1510f2c76` | YES |
| C092 | 8 | avast/retry-go (`98185104`) | ELIGIBLE | #153 — Intelligent Retry Throttling Proposal | `5bccbfa9340dfe6609f4ecfce30c971e2756c796` | YES |
| C093 | 9 | cenkalti/backoff (`17192780`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C094 | 10 | pkg/errors (`48643510`) | ELIGIBLE | #89 — Proposal: Optional cause | `839d9e913e063e28dfd0e6c7b7512793e0a48be9` | YES |
| C095 | 11 | cockroachdb/errors (`190994178`) | ELIGIBLE | #162 — Errors returned from Join are incompatible with errors returned the standard lib's errors.Join | `fc93249bf0c739ca6f4dcac20260d52302d3e3a3` | YES |
| C096 | 12 | uber-go/multierr (`85069480`) | ELIGIBLE | #23 — Zap integration (again) | `3c4937480c32f4c13a875a1829af76c98ca3d40a` | YES |
| C097 | 1 | natefinch/lumberjack (`20831114`) | ELIGIBLE | #152 — Allow active log file to be located in a separated directory | `47ffae23317c5951a2a6267a069cf676edf53eb6` | YES |
| C098 | 2 | rs/xid (`45938451`) | ELIGIBLE | #108 — Output an all-uppercase xid. | `18ae5e39a0030895989e8f0a4291353be7b4a493` | YES |
| C099 | 3 | segmentio/ksuid (`90921999`) | ELIGIBLE | #89 — แนะนำ 4 เว็บ สล็อต pg เว็บตรง แตกหนัก \| จัดอันดับ 4 เว็บ ด้วยระบบ Auto เว็บสล็อต ที่ดีที่สุด | `d33724947fcfba7949906c2b1821e96a1c8d06e7` | YES |
| C100 | 4 | oklog/ulid (`75744278`) | ELIGIBLE | #130 — Comparing to UUIDv7 | `96c4edf226ef639c92f96f42c7c2a161ae0e1a66` | YES |
| C101 | 5 | hashicorp/raft (`14128006`) | ELIGIBLE | #695 — Data divergence (Safety violation) due to Async Heartbeat | `54badfbf1b4133b294511b1f011ea441f16a2c0a` | YES |
| C102 | 6 | hashicorp/memberlist (`12712630`) | ELIGIBLE | #45 — Ping a node that tries to join the cluster before letting it join | `3636f9694d601b5f68da11676d59cdf8a4c9dfe3` | YES |
| C103 | 7 | golang/sync (`45226685`) | NO_CANDIDATE | — | NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS | N/A |
| C104 | 8 | jackc/pgx (`9120526`) | ELIGIBLE | #2611 — driver.Valuer existence takes precedence over codec for nil values | `221f9393491be27b72fbc1f9f1000a58a1aeff9d` | YES |
| C105 | 9 | go-sql-driver/mysql (`7083242`) | ELIGIBLE | #1497 — Make parseDateTime and friends (format..., parseBinary...) public | `278a0b9e6b34ccc52aa213681836a79336714d34` | YES |
| C106 | 10 | redis/go-redis (`5179099`) | ELIGIBLE | #3709 — Subscribe on Cluster client pins all subscriptions to a single shard instead of distributing across nodes | `33ca5cb864ce5567e8c955f66aba2723e89100d3` | YES |
| C107 | 11 | dgraph-io/badger (`80087836`) | ELIGIBLE | #2334 — RunValueLogGC gives up when the active vlog file tops the discard table, skipping reclaimable older files | `1c9a02401b57388b23ab9f0d400bff4735849c52` | YES |
| C108 | 12 | cockroachdb/pebble (`141339868`) | ELIGIBLE | #6175 — CRC32C mismatch reported for L6 SST, but standalone sstable check passes and file size matches manifest | `5365786c4c798c51d5d8fecfe89c3e0e1f67182c` | YES |
