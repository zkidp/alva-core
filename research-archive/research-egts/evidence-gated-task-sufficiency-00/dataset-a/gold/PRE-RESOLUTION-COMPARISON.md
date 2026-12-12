# Dataset A Pre-Resolution Agreement / Disagreement

```text
n                         : 90
exact class agreement     : 78/90 (0.866667)
Cohen's kappa              : 0.736585
detailed agreement         : 0/90
requires third resolution  : 90
initial records modified  : NO
```

| workload | issue | adj-1 | adj-2 | disagreement dimensions |
|---|---|---|---|---|
| W001 | `bytedance/sonic#884` | B | C | class, candidate_obligations, gate_states |
| W002 | `tidwall/sjson#94` | A | A | candidate_obligations |
| W003 | `segmentio/encoding#120` | B | B | candidate_obligations |
| W004 | `vmihailenco/msgpack#327` | B | B | candidate_obligations |
| W005 | `mholt/archiver#432` | C | C | candidate_obligations |
| W006 | `bufbuild/protocompile#756` | B | B | candidate_obligations |
| W007 | `ulikunitz/xz#42` | A | A | candidate_obligations |
| W008 | `google/flatbuffers#8957` | A | A | candidate_obligations |
| W009 | `pelletier/go-toml#980` | B | B | candidate_obligations |
| W010 | `minio/simdjson-go#95` | A | A | candidate_obligations |
| W011 | `qri-io/jsonschema#80` | B | C | class, candidate_obligations, gate_states |
| W012 | `swaggest/jsonschema-go#136` | A | A | candidate_obligations |
| W013 | `invopop/jsonschema#151` | B | B | candidate_obligations |
| W014 | `cel-expr/cel-go#366` | C | C | candidate_obligations, gate_states |
| W015 | `open-policy-agent/opa#9067` | B | B | candidate_obligations |
| W016 | `hapijs/joi#3112` | B | B | candidate_obligations |
| W017 | `express-validator/express-validator#636` | B | B | candidate_obligations |
| W018 | `python-jsonschema/jsonschema#1328` | B | A | class, candidate_obligations, gate_states |
| W019 | `pydantic/pydantic#13617` | B | A | class, candidate_obligations, gate_states |
| W020 | `python-validators/validators#442` | B | B | candidate_obligations |
| W021 | `cloudflare/circl#314` | A | A | candidate_obligations |
| W022 | `smallstep/certificates#2731` | B | B | candidate_obligations |
| W023 | `letsencrypt/boulder#4620` | A | A | candidate_obligations |
| W024 | `sigstore/cosign#5039` | B | B | candidate_obligations, gate_states |
| W025 | `google/go-tpm#259` | A | A | candidate_obligations |
| W026 | `hashicorp/vault#32092` | B | B | candidate_obligations |
| W027 | `FiloSottile/age#731` | B | A | class, candidate_obligations, gate_states |
| W028 | `FiloSottile/mkcert#104` | A | A | candidate_obligations |
| W029 | `gorilla/sessions#288` | B | B | candidate_obligations |
| W030 | `alexedwards/scs#267` | A | A | candidate_obligations |
| W031 | `hako/durafmt#32` | B | B | candidate_obligations |
| W032 | `arrow-py/arrow#1294` | B | B | candidate_obligations |
| W033 | `python-pendulum/pendulum#917` | B | B | candidate_obligations |
| W034 | `scrapinghub/dateparser#1291` | A | A | candidate_obligations |
| W035 | `kennethreitz/maya#156` | A | A | candidate_obligations |
| W036 | `date-fns/date-fns#4284` | B | B | candidate_obligations |
| W037 | `iamkun/dayjs#1119` | A | A | candidate_obligations |
| W038 | `wanasit/chrono#609` | B | B | candidate_obligations, gate_states |
| W039 | `moment/luxon#1774` | B | C | class, candidate_obligations, gate_states |
| W040 | `JodaOrg/joda-time#90` | B | C | class, candidate_obligations, gate_states |
| W041 | `bits-and-blooms/bloom#106` | A | A | candidate_obligations |
| W042 | `google/btree#62` | B | B | candidate_obligations |
| W043 | `tidwall/btree#58` | A | A | candidate_obligations |
| W044 | `yourbasic/graph#12` | B | B | candidate_obligations |
| W045 | `iancoleman/orderedmap#37` | A | A | candidate_obligations |
| W046 | `elliotchance/orderedmap#59` | B | B | candidate_obligations |
| W047 | `zyedidia/generic#54` | B | B | candidate_obligations |
| W048 | `HdrHistogram/hdrhistogram-go#49` | A | A | candidate_obligations |
| W049 | `grantjenks/python-sortedcontainers#252` | A | A | candidate_obligations |
| W050 | `dgraph-io/ristretto#485` | B | B | candidate_obligations |
| W051 | `bufbuild/buf#4629` | B | B | candidate_obligations |
| W052 | `google/go-containerregistry#2376` | B | B | candidate_obligations |
| W053 | `ko-build/ko#791` | A | A | candidate_obligations |
| W054 | `goreleaser/nfpm#1123` | A | A | candidate_obligations |
| W055 | `reviewdog/reviewdog#991` | B | B | candidate_obligations, gate_states |
| W056 | `mvdan/sh#813` | B | B | candidate_obligations |
| W057 | `magefile/mage#558` | B | B | candidate_obligations |
| W058 | `urfave/cli#2372` | B | B | candidate_obligations |
| W059 | `alecthomas/kong#255` | B | B | candidate_obligations |
| W060 | `charmbracelet/bubbletea#1698` | B | B | candidate_obligations |
| W061 | `joho/godotenv#285` | B | B | candidate_obligations |
| W062 | `joeshaw/envdecode#29` | C | C | candidate_obligations, gate_states |
| W063 | `spf13/cast#356` | B | B | candidate_obligations |
| W064 | `gookit/config#189` | B | C | class, candidate_obligations, gate_states |
| W065 | `darccio/mergo#303` | A | B | class, candidate_obligations, gate_states |
| W066 | `magiconair/properties#68` | B | A | class, candidate_obligations, gate_states |
| W067 | `mcuadros/go-defaults#19` | B | B | candidate_obligations |
| W068 | `subosito/gotenv#31` | A | A | candidate_obligations |
| W069 | `hashicorp/hcl#788` | C | B | class, candidate_obligations, gate_states |
| W070 | `naoina/toml#36` | B | B | candidate_obligations |
| W071 | `julienschmidt/httprouter#311` | B | B | candidate_obligations |
| W072 | `grpc/grpc-go#9313` | B | B | candidate_obligations, gate_states |
| W073 | `gofiber/fiber#4605` | B | B | candidate_obligations, gate_states |
| W074 | `zeromicro/go-zero#5515` | B | B | candidate_obligations |
| W075 | `grpc-ecosystem/grpc-gateway#5326` | A | A | candidate_obligations |
| W076 | `swaggo/swag#1913` | B | B | candidate_obligations |
| W077 | `hashicorp/go-retryablehttp#201` | B | B | candidate_obligations, gate_states |
| W078 | `avast/retry-go#153` | B | B | candidate_obligations, gate_states |
| W079 | `pkg/errors#89` | B | B | candidate_obligations |
| W080 | `cockroachdb/errors#162` | A | A | candidate_obligations |
| W081 | `natefinch/lumberjack#152` | B | B | candidate_obligations |
| W082 | `rs/xid#108` | B | B | candidate_obligations |
| W083 | `segmentio/ksuid#89` | A | A | candidate_obligations |
| W084 | `oklog/ulid#130` | A | B | class, candidate_obligations, gate_states |
| W085 | `hashicorp/raft#695` | B | B | candidate_obligations, gate_states |
| W086 | `hashicorp/memberlist#45` | B | B | candidate_obligations |
| W087 | `jackc/pgx#2611` | B | B | candidate_obligations |
| W088 | `go-sql-driver/mysql#1497` | B | B | candidate_obligations |
| W089 | `redis/go-redis#3709` | B | B | candidate_obligations |
| W090 | `dgraph-io/badger#2334` | B | B | candidate_obligations |
