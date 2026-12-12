# SPEC-AVAIL-00 — Phase A Freeze

> Phase A candidate selection is frozen here. Phase B obligation extraction has **not** begun.

## Protocol provenance

```text
protocol_commit          : b494d24
protocol_freeze_commit   : 372e779a60cab7bdbcc9ad1f208fc1ef34425b28
checking_system_baseline : cd73ae8

candidate_manifest_sha256 : 19F73CC1336154002188CE152CD0983C5EFC3C014D08D95C3127BFB62867A68A
selection_record_sha256   : 8723B8C9CE82BE0D22B3399E0392DE4A7134C242AAE980C6F9AC22F80C7E9BCF
selection_audit_sha256    : F305A9FBF46B7C0064D3B2B434A3F7DDD33BE84D210F8E6B8E80E506CE7A0CA1
```

## Frozen selected identities

The immutable repository component of each sealed identity is the commit strictly preceding task creation. `descriptor_sha256` hashes the canonical neutral descriptor (`candidate_id`, repo, issue number, title, creation timestamp, title-derived domain, base commit, base-commit timestamp). It is an identity/provenance hash; semantic contents remain sealed and are not interpreted in Phase A.

| workload | candidate | domain | source-tree pin | descriptor SHA-256 | sealed |
|---|---|---|---|---|---|
| W1 | C01 — `arran4/golang-ical#143` | calendar metadata / color representation | `f817e14cadc282fc6438eba1c3dc2385a3ec5c03` | `474BE8219AC0399A7E1BA58D53AB3227E1935EC3278DE9451801971FA412791F` | YES |
| W2 | C03 — `go-yaml/yaml#1071` | serialization / multiline whitespace | `f6f7691b1fdeb513f56608cd2c32c51f8194bf51` | `031D339BF04CC62F3F589A93A554D52B9F9381EB41F082EAF2C43418DB4D20F4` | YES |
| W3 | C04 — `BurntSushi/toml#470` | configuration syntax / inline-collection validation | `b66ba2a06c25e1fd378bc5c883f131bbe61fb41e` | `27642B9611F7ADED5AE0F2B8FE6AC0C0A08BA90A2B68C891D146012BF4D3EBE0` | YES |
| W4 | C06 — `validatorjs/validator.js#2863` | datetime validation / RFC3339 | `a79ff980ab14257e795332989e497bdff3218e87` | `4306B599992E8EF54625D64B30A12602611F19DBE68E22E48AB0E4DD62A543D0` | YES |
| W5 | C08 — `go-task/task#2972` | remote include / credential masking | `37898d9102f8b97fa898bc7ff8a3c4dd2d06e61d` | `C9489101B4B9266B34625803673FAB313C43A8CADA6198BD37808CF9AAE03B4F` | YES |
| W6 | C10 — `mattn/go-sqlite3#1447` | database statement cache / schema-change consistency | `e27b5e9fc34ea20ee959fe5757ccd7c19a464e40` | `C09B0556E72F3C1D81AD2D30EB4A557032769612B9418AC258A03343D93CF697` | YES |

## Freeze facts

```text
candidate_pool_size                 : 10
selected_count                      : 6
selected_distinct_domains           : 6
semantic_contents_used_for_selection: NO
specification_richness_considered   : NO
checker_capability_considered       : NO
expected_bottleneck_considered      : NO
detailed_acceptance_semantics_read  : NO
obligation_extraction_begun         : NO
phase_c_coding_begun                : NO
diagnostic_gates_evaluated          : NO
compiler_or_checker_modified        : NO
```

### Seal boundary

The Phase-A records freeze **identity and provenance** without opening semantic contents. The source trees are content-addressed by the recorded Git commits. Task semantics must be unsealed in Phase B from the captured task bundle corresponding to these frozen identities; a later re-fetch must not silently substitute changed task text. If the local capture cannot reproduce a selected identity at Phase-B unseal, stop with `HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE` rather than repairing the bundle post hoc.

`freeze_record_commit` is intentionally left for the repository commit that records these four Phase-A artifacts; do not invent a self-hash here.

```text
freeze_record_commit : 13aec96bafe15a88f21cadd6f0513874fd7f9108
```

```text
SPEC_AVAIL_PHASE_B_READY_FOR_REVIEW
```
