# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — DATASET-A-PROTOCOL-DRAFT

```text
status       : DATASET_A_PROTOCOL_REVISED_READY_FOR_FREEZE_REVIEW
               (not frozen; awaiting protocol-owner freeze review)
date         : 2026-08-24
branch       : codex/evidence-gated-task-sufficiency-00
master       : PROTOCOL.md (da6d378; SHA F12BFD7D6FEEEF1DA7B896A37A119833487D1559A7AFDF3DFF733B3117566ECC)
scope        : Dataset A — Naturalistic cross-section (Estimand A)
```

## Mandated freeze items (from master PROTOCOL.md block 6)

```text
1. exact n
2. domain quota
3. source universe
4. novelty rule
5. acquisition total function
6. candidate selection
7. quota-failure terminal
```

## 1. Exact n (candidate)

```text
90 workloads (9 domains x 10).
```

## 2. Domain quota (candidate)

```text
Exactly 10 workloads per domain; domains reused from the frozen
eligibility pilot:
  serialization/parsing
  validation
  security/privacy
  date-time
  data-structure/algorithm
  build/tooling
  configuration
  API/error semantics
  other
```

## 3. Source universe (candidate; concrete list, fixed within-domain order)

```text
12 sources per domain x 9 domains = 108 repositories.
Within-domain order is fixed as listed; selection takes the first 10
eligible in this order.

serialization/parsing (12):
  1.  bytedance/sonic
  2.  tidwall/sjson
  3.  segmentio/encoding
  4.  vmihailenco/msgpack
  5.  mholt/archiver
  6.  bufbuild/protocompile
  7.  emicklei/proto
  8.  ulikunitz/xz
  9.  google/flatbuffers
  10. pelletier/go-toml
  11. minio/simdjson-go
  12. goccy/go-yaml

validation (12):
  1.  qri-io/jsonschema
  2.  swaggest/jsonschema-go
  3.  invopop/jsonschema
  4.  google/cel-go
  5.  open-policy-agent/opa
  6.  hapijs/joi
  7.  express-validator/express-validator
  8.  python-jsonschema/jsonschema
  9.  pydantic/pydantic
  10. python-validators/validators
  11. alecthomas/voluptuous
  12. networknt/json-schema-validator

security/privacy (12):
  1.  lestrrat-go/jwx
  2.  cloudflare/circl
  3.  smallstep/certificates
  4.  letsencrypt/boulder
  5.  sigstore/cosign
  6.  google/go-tpm
  7.  hashicorp/vault
  8.  FiloSottile/age
  9.  FiloSottile/mkcert
  10. gorilla/sessions
  11. alexedwards/scs
  12. zmap/zcrypto

date-time (12):
  1.  hako/durafmt
  2.  arrow-py/arrow
  3.  sdispater/pendulum
  4.  scrapinghub/dateparser
  5.  kennethreitz/maya
  6.  date-fns/date-fns
  7.  iamkun/dayjs
  8.  wanasit/chrono
  9.  moment/luxon
  10. JodaOrg/joda-time
  11. moment/moment
  12. MenoData/Time4J

data-structure/algorithm (12):
  1.  willf/bloom
  2.  willf/bitset
  3.  google/btree
  4.  tidwall/btree
  5.  yourbasic/graph
  6.  iancoleman/orderedmap
  7.  elliotchance/orderedmap
  8.  huandu/skiplist
  9.  zyedidia/generic
  10. codahale/hdrhistogram
  11. grantjenks/python-sortedcontainers
  12. dgraph-io/ristretto

build/tooling (12):
  1.  bufbuild/buf
  2.  google/go-containerregistry
  3.  google/ko
  4.  goreleaser/nfpm
  5.  reviewdog/reviewdog
  6.  mvdan/sh
  7.  magefile/mage
  8.  urfave/cli
  9.  alecthomas/kong
  10. charmbracelet/bubbletea
  11. caarlos0/env
  12. buildpacks/pack

configuration (12):
  1.  joho/godotenv
  2.  joeshaw/envdecode
  3.  sethvargo/go-envconfig
  4.  spf13/cast
  5.  gookit/config
  6.  imdario/mergo
  7.  magiconair/properties
  8.  mcuadros/go-defaults
  9.  subosito/gotenv
  10. hashicorp/hcl
  11. naoina/toml
  12. fatih/structs

API/error semantics (12):
  1.  julienschmidt/httprouter
  2.  grpc/grpc-go
  3.  gofiber/fiber
  4.  zeromicro/go-zero
  5.  grpc-ecosystem/grpc-gateway
  6.  swaggo/swag
  7.  hashicorp/go-retryablehttp
  8.  avast/retry-go
  9.  cenkalti/backoff
  10. pkg/errors
  11. cockroachdb/errors
  12. uber-go/multierr

other (12):
  1.  natefinch/lumberjack
  2.  rs/xid
  3.  segmentio/ksuid
  4.  oklog/ulid
  5.  hashicorp/raft
  6.  hashicorp/memberlist
  7.  golang/sync
  8.  jackc/pgx
  9.  go-sql-driver/mysql
  10. go-redis/redis
  11. dgraph-io/badger
  12. cockroachdb/pebble
```

## 4. Canonical source identity + novelty rule (candidate; metadata only)

```text
SOURCE_IDENTITY :=
  github_repository_id
  + canonical_full_name_at_freeze

github_repository_id is authoritative.
canonical_full_name_at_freeze is descriptive metadata frozen at protocol
time. The listed slug remains proposed_slug / input_alias / historical_slug.

A later rename that preserves github_repository_id does NOT change the
frozen source identity. A repository deleted or inaccessible at Dataset A
acquisition remains governed by SOURCE_UNAVAILABLE / NO_CANDIDATE or the
infrastructure-failure rules in block 5.

If multiple proposed slugs resolve to the same github_repository_id:
  HOLD_DATASET_A_PROTOCOL_FREEZE_PENDING_CANONICAL_REPOSITORY_IDENTITY_LOCK

Protocol-owner ruling:
  PROTOCOL_OWNER_RULING_DATASET_A_UNRESOLVED_PRIOR_SOURCE_TOKEN_00

PRIOR is partitioned into:
  PRIOR_REPOSITORY_IDENTITIES
    = 74 authoritative GitHub repository IDs
  UNRESOLVED_PRIOR_SOURCE_TOKENS
    = { mileusna/ical }

A source counts in PRIOR_REPOSITORY_IDENTITIES iff it was used as a
workload/source repository or entered a frozen source universe in an ALVA
evidence packet AND its authoritative GitHub repository ID is recoverable
from frozen evidence or repository metadata.

A frozen source-universe token that failed repository resolution at its
historical acquisition point, produced no candidate workload, produced no
repository/issue byte capture, and has no authoritative GitHub repository ID
in frozen evidence is UNRESOLVED_PRIOR_SOURCE_TOKEN, not
PRIOR_REPOSITORY_IDENTITY. Supporting mentions do not count.

Prior universe expanded (75 repos):
  the 48 repos listed in normative-boundary-eligibility-00/
  SOURCE-UNIVERSE-NOVELTY-AUDIT.md
  PLUS the 27 frozen eligibility universe repos.

Authoritative novelty comparison:
  proposed github_repository_ids
  intersect
  PRIOR_REPOSITORY_IDENTITIES
  = EMPTY

Canonical-name intersection is reported as a descriptive cross-check, but
repository ID is the authoritative novelty identity.

Mechanical audit (SOURCE-IDENTITY-AUDIT.md/.json; repository metadata only;
NO issue enumeration or semantics):
  proposed slugs                      = 108
  resolved proposed repository IDs    = 108
  unique proposed repository IDs      = 108
  redirected proposed aliases         = 8 (explicitly recorded)
  PRIOR_REPOSITORY_IDENTITIES          = 74
  UNRESOLVED_PRIOR_SOURCE_TOKENS       = { mileusna/ical }
  proposed IDs intersect prior repository IDs = EMPTY
  canonical-name intersection              = EMPTY
  unresolved-token exact-name guard        = PASS

Result:
  PASS_BOUNDED_IDENTITY_NOVELTY_WITH_1_UNRESOLVED_PRIOR_SOURCE_TOKEN

Conservative unresolved-token guard:
  normalized proposed_slug != unresolved prior token
  normalized canonical_full_name != unresolved prior token

This guard prevents explicit token reuse only. It is not repository-identity
evidence and is not used as a novelty substitute.

Bounded novelty claim:
  The 108 proposed repositories have 108 unique GitHub repository IDs, with
  no intersection against all 74 prior repository identities recoverable
  from frozen evidence. One historical frozen source token, mileusna/ical,
  never resolved to a repository during its prior acquisition and has no
  recoverable authoritative repository ID; it is therefore retained
  separately as an unresolved prior source token rather than silently
  assigned or inferred an identity. No repository-identity disjointness
  claim is made for that unresolved token.

No claim is made about the hypothetical historical GitHub identity, if any,
of mileusna/ical. No identity is inferred from names, search results, or
supporting material.
```

## 5. Acquisition total function (candidate; fully operationalized)

```text
Per-issue eligibility (in frozen order):
  1. issue is NOT a pull request;
  2. A/B ordering: A = task-labeled issues first, B = remaining;
  3. JUNK predicate (inherited);
  4. pre-T0 base commit exists (default branch; commit.committer.date
     < issue created_at; lex-smallest SHA tie);
  5. acceptance_test_artifact_exists (inherited filename predicate);
  6. exclusion / provenance screens.

Scanner continuation (corrected semantics, inherited ONLY as semantics):
  scan A then B; apply ALL per-issue screens to every issue; failure ->
  continue to the next issue; select the FIRST issue surviving ALL
  screens. This is the corrected continuation rule, NOT the historical
  first-non-JUNK shortcut.

Source / capture handling (frozen; infrastructure failures NEVER become
NO_CANDIDATE):
  - acquisition resolves by frozen github_repository_id; the canonical
    full name at acquisition may differ after a rename without changing
    source identity
  - repository definite 404 / not found      -> NO_CANDIDATE
                                              (recorded SOURCE_UNAVAILABLE)
  - no issue survives all screens            -> NO_CANDIDATE
  - transient network / auth / rate-limit /
    5xx during acquisition                   -> HOLD_DATASET_A_ACQUISITION_FAILURE
  - issue determined eligible but byte
    capture fails or is incomplete           -> HOLD_DATASET_A_CAPTURE_INCOMPLETE

Infrastructure failures do NOT advance the scan or change the sample.
```

## 6. Candidate selection (candidate)

```text
Per domain: take the FIRST 10 eligible sources in the fixed within-domain
order; one workload per repository. All eligible candidates captured and
hash-frozen BEFORE final selection. Outcome-blind: no A/B/C/D inspection
during selection.
```

## 7. Quota-failure terminal (candidate)

```text
If any domain yields fewer than 10 eligible workloads:
  HOLD_DATASET_A_DOMAIN_QUOTA_UNSATISFIABLE
The acquisition function may NOT be relaxed after observing results to
reach the quota; the 12->10 buffer is fixed at this freeze.
```

## Provenance pins (candidate)

```text
primitive acquisition definitions:
  SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00
  commit 96d5d34e2410ac2e3877424aa26e356c0cc39432
  file   semantic-evidence-ingestion-heldout-00/WORKLOAD-SELECTION.md
  SHA-256 14BA04FF387301BCF998AD73387FCC0761C19825353F83D359767744DD8F0C95

scanner-continuation correction (semantics only):
  NORMATIVE-BOUNDARY-ELIGIBILITY-00
  commit 004d834
  file   phase-a/PHASE-A-EXECUTION-ERRATUM.md
  SHA-256 7289C05B9657D41BABABF1AE3A7B11B5120F39DE58FB3AC03ABF7E1AF019EC03

NOT inherited:
  the Python acquisition implementation at
  004d834:tools/acquire_pool_phase_a.py (SHA 5A8D1030...) as a whole —
  it hardcodes the old 27-source universe and packet environment. Only the
  corrected scanner semantics above are inherited.
```

## Additional frozen-boundary items (candidate)

```text
hash/identity gate      : every captured bundle verified against its
                          HASHES.sha256 before any semantic reading
gold adjudication       : per master block 3 (dual 100% + third-adjudicator
                          consensus; kappa descriptive; gold frozen before
                          any model output)
records                 : CANDIDATE-MANIFEST / CAPTURE-MANIFEST /
                          SELECTION / SELECTION-AUDIT / freeze, all with
                          SHA-256
```

## Stage boundary

```text
This protocol, once frozen, authorizes ONLY Dataset A enumeration /
construction and its gold adjudication. It does NOT authorize:
  Dataset B work
  model runs
  semantic capability / implementation work
```

## Stop condition

```text
Stop for protocol-owner review BEFORE enumeration. This draft is NOT
frozen; Dataset A enumeration is NOT AUTHORIZED.
```
