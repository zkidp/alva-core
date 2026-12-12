# SPEC-WEIGHT-00 — Addressability & Contract-Density Audit Report (Session B)

> Read-only evidence audit performed exactly as frozen in
> `SPEC-WEIGHT-00-PROTOCOL.md` (frozen 2026-08-22, protocol SHA-256
> `E2E769E571A0EC93F4AF5B612CFB57E0DF0AFB95A479B387CB938B93C54EE8BD`).
> No compiler, parser, checker, AIR, codegen, AEP, runtime semantics,
> contracts, base programs, frozen classifications, thresholds, or protocol
> files were modified. No DECISION.md is written (Session C's job).

## 1. Input integrity and snapshot reconciliation

All inputs were read-only. The immutable base snapshots were taken from
`alva-research/spec-weight/workspaces/` and every per-file SHA-256 was
verified against the frozen `SHA256SUMS` / `WORKSPACE-MANIFEST.json`
(zero mismatches). The `RUN-TO-BASE-MAP.json` `base_src_sha256` /
`base_air_sha256` values equal the authoring-time `base_src` / `base_air`
hashes in `confirmatory/SUITE-MANIFEST.json` for all 64 confirmatory runs
(0 mismatches), including the six runs audited here (r19, r37, r49, r53,
r63, r64). The host-side directory-level aggregation used to produce those
values could not be reproduced on this machine; the reconciliation above is
the verified equality of the recorded frozen values plus the verified
per-file hashes of the export contents.

The frozen G6 labels were consumed unchanged from
`CONFIRMATORY-01-MECHANISM-AGGREGATE.json` (`refined_failure_taxonomy`,
`g67_separation`, `g6_taxonomy_22fails`, `contract_observability_audit`)
and `CONFIRMATORY-01-FINAL-INTERPRETATION.md` section 6.

## 2. Part 1 — Historical addressability of the frozen G6a–G6d residuals

Per-case result table (frozen fields only):

| case | class | existing pre? | existing post? | existing inv? | pre-existing? | relevant? | reasoning_requirements | compiler_known_only | deterministically_decidable_without_general_theorem_proving |
|---|---|---|---|---|---|---|---|---|---|
| r19 t16 | G6a local semantic | no | no | no | no | no | (none — no declaration) | no | no |
| r37 t14 | G6b consumer wiring | no | no | no | no | no | (none — no declaration) | no | no |
| r49 t08 | G6b consumer wiring | no | no | no | no | no | (none — no declaration) | no | no |
| r53 t10 | G6c dispatch integration (+G7) | no | no | no | no | no | (none — no declaration) | no | no |
| r64 t11 | G6d validation boundary | no | no | no | no | no | (none — no declaration) | no | no |

### 2.1 r19 / t16 (G6a)

- Immutable base snapshot: `confirmatory/t16/base-src/src/till.alva`
  (SHA-256 `4AD825E7A11EF8C1BF9CDADB2E65940DD949911296352AC809E52A352328B89F`);
  `base-air/t16.air` (`CCCA08797E1B00834FDC591FC69A023310D96C3E8CDA80C47FFD0B8F91FE5864`);
  RUN-TO-BASE-MAP base_src `F2E92E7A…`, base_air `AA9909518D…` (== SUITE-MANIFEST).
  Base program contains **no** `(pre|post|inv)` clauses and the AIR contains no contract nodes.
- Final implementation: `tmp/session-b-finalstates/r19/out/t16/src/t16_till.rs`
  (SHA-256 `E49B56FE83BED77558197370543ED142E26754D68BC9C3C8BFA2013F3E4FF921`).
  `transfer()` inverts the insufficient-balance branch: `if fb < amount { Ok(apply_transfer(...)) }`,
  then applies the new floor `fb - amount >= 100`. Manifest `contract_hash` is the SHA-256 of the
  empty string for every exported function; no contract code is emitted in the generated Rust.
- Verdict: no relevant contract existed before the failing run; the final implementation
  contradicts no declaration (there is none). The failure is defined only by the hidden
  verifier/task-spec semantics (floor precondition and no-partial-effect), which are not
  compiler-owned. **NOT ADDRESSABLE AS HISTORICAL EVIDENCE.**

### 2.2 r37 / t14 (G6b, benchmark-contract caveat)

- Immutable base snapshot: `confirmatory/t14/base-src/src/park.alva`
  (SHA-256 `9E1C3A8B17322D2FE0966299ECD244E9B4D3DC2A76042BA00D5A4D17BB0CF4AA`);
  `base-air/t14.air` (`2CFA467CDDF4E3C41FE2A4325E5A99B333AB27704A76630F17C72DDC293EADBD`);
  RUN-TO-BASE-MAP base_src `2B61ABB8…`, base_air `ADC55F9E…` (== SUITE-MANIFEST).
  Base program contains **no** contract clauses/nodes.
- Final implementation: `tmp/session-b-finalstates/r37/out/t14/src/t14_park.rs`
  (SHA-256 `0CAAD01169CA314BEE5036A0C1919E1AF5CA674A8E63E2DA75B1D66620668B7A`).
  `extended_total` is correct (`hours*rate + extra_hours*rate`); the driver's `extended`
  branch hardcodes `extra_hours = 2` for both entries. No contracts in final state.
- Verdict: no pre-existing contract; the frozen CONFIRMATORY-01 observability audit already
  records r37 as "UNDERSPECIFIED driver-scenario contract" — the expected `extra_hours`
  values are hidden-verifier-specific and not derivable from any public/declared contract.
  **NOT ADDRESSABLE AS HISTORICAL EVIDENCE.**

### 2.3 r49 / t08 (G6b)

- Immutable base snapshot: `confirmatory/t08/base-src/src/alert.alva`
  (SHA-256 `600BC6DFDD7D37BB07B69BB7FD5DFA4AFF3ED2813E166C27183C44C64928D979`);
  `base-air/t08.air` (`E0C77365EF43378266D8BB89D2B96FA93A6B78D5CA521659CC959AD6CDA04BDA`);
  RUN-TO-BASE-MAP base_src `2B641D89…`, base_air `D0E31BDC…` (== SUITE-MANIFEST).
  Base program contains **no** contract clauses/nodes.
- Final implementation: `tmp/session-b-finalstates/r49/out_final/t08/src/t08_alert.rs`
  (SHA-256 `7AB2CE883717D1AB208E4F4E793B481C7164536AB3E2FD219E4E04A6D3997EED`).
  `priority` is correct and consumed by `line`/`urgent_count`; `summary()` takes no
  parameter and hardcodes the 3-alert `scenario_critical()` dataset. No contracts in final state.
- Verdict: no pre-existing contract; the `summary(alerts)` parameter obligation is
  task-spec prose only. **NOT ADDRESSABLE AS HISTORICAL EVIDENCE.**

### 2.4 r53 / t10 (G6c + G7)

- Immutable base snapshot: `confirmatory/t10/base-src/src/exam.alva`
  (SHA-256 `125DC323A0B4CF1D6B9DE24D6C6A6256557CAEB6B130A640EA6108762C72371F`);
  `base-air/t10.air` (`BCB85AC74DDE1F92DDF5B19800ACA50C1FAB521CD6E58D582F532688017AFC56`);
  RUN-TO-BASE-MAP base_src `48234335…`, base_air `6DAE4A87…` (== SUITE-MANIFEST).
  Base program contains **no** contract clauses/nodes.
- Final implementation: `tmp/session-b-finalstates/r53/out/t10/src/t10_exam.rs`
  (SHA-256 `8B742793FC0363036E37A137CE0B02E539D411802C61CCE4B191C81E109274A9`).
  `level_of`/`score_one` correct; `score_all()` is parameterless and wired into the `edge`
  scenario (extra `TOTAL` line breaks the preserved edge behavior); the `all` scenario
  branch is missing entirely (G7 aspect). No contracts in final state.
- Verdict: no pre-existing contract. **NOT ADDRESSABLE AS HISTORICAL EVIDENCE.**

### 2.5 r64 / t11 (G6d)

- Immutable base snapshot: `confirmatory/t11/base-src/src/codes.alva`
  (SHA-256 `27915C97037351E6A08371424C09E12B6D1DDB31C3C2A0311B5DA323F527180C`);
  `base-air/t11.air` (`53FFB82725FE30C54AC6FE821AB9EC5AE0C12DE19077AC8FDE6AA82F29A35949`);
  RUN-TO-BASE-MAP base_src `48E38238…`, base_air `CD8C86DE…` (== SUITE-MANIFEST).
  Base program contains **no** contract clauses/nodes.
- Final implementation: `tmp/session-b-finalstates/r64/out2/t11/src/t11_codes.rs`
  (SHA-256 `AD1D8EA5A608B8F079F312766941ECDE49BB385B0937296F1219468CBB5DC619`).
  `normalize` strips `-`/` ` and re-validates with a separator-count guard: rejects the
  valid `A 1 2 3` variant and accepts invalid `AB-12` (3-digit suffix length not enforced).
  No contracts in final state. r63 (same task, CONTROL) is G7 — `normalize` unchanged —
  and is outside the frozen G6a–G6d list.
- Verdict: no pre-existing contract. **NOT ADDRESSABLE AS HISTORICAL EVIDENCE.**

### 2.6 Part 1 conclusion

No frozen G6a–G6d residual is addressable by a pre-existing declared contract: 0/5 sites
had any contract before the failing run, the final implementations contain no contracts
either, and every failure is defined only against hidden-verifier/task-spec expectations.
No reasoning-requirement class from the frozen taxonomy is exercised by any case, and no
conflict is deterministically decidable from compiler-owned facts. Any contract that might
have been added after a run is excluded by the hard rule; none were found anyway.

## 3. Part 2 — Contract density (frozen metrics, separate denominators)

### HISTORICAL_CORPUS (workspaces/heldout + workspaces/confirmatory base-src)

| metric | value |
|---|---|
| functions | 322 (28 tasks, 37 base-src files) |
| contracted functions | 0 |
| overall_contract_function_density | 0 |
| pre_density | 0 |
| post_density | 0 |
| inv_density | 0 |
| modified_function_contract_density | 0 (0 contracted among 13 unique modified functions observed across the 6 supplied final states; numerator 0 under any denominator) |
| G6a_G6d_site_contract_density | 0 (0/5 sites with relevant pre-existing contracts) |
| contract_clause_density | 0.0 pre/post clauses per 100 functions |

Full-corpus scan: no `(pre|post|inv)` clauses in any base-src file; byte scan of all
base-air files for the `contract` node token: 0 hits. Final manifests for the six supplied
runs report `contract_hash` = SHA-256 of the empty string, and no `debug_assert` contract
emission exists in the generated Rust.

### AUTHORING_POOL (AUTHORING-POOL-MANIFEST.json)

All 5 assets (b1-build-fixture, contexts, heldout-capability-catalog, heldout-rfc0006,
heldout-rfc0007) exist only on the experiment host (`/home/ubuntu/replay/…`). The frozen
manifest contains no file hashes; the only local mirror (workload-replay/tasks/b1) has a
size mismatch (110288 vs 107429 bytes) and cannot be authenticated as the frozen asset.
Per the frozen rule, these are recorded as **host-only** and **no density numbers are
invented** for the authoring pool.

## 4. Part 3 — Authoring ceiling

`ELIGIBLE_INDEPENDENT_TARGET_SEEDS = 0`.

All five AUTHORING_POOL candidates are host-only and could not be inspected, so no candidate
can be shown to be a base program already containing relevant contracts, and the frozen
independence definition (no renamings, literal substitutions, duplicated variants, or
cases derived from the same historical failure) cannot be applied. Separately, the only
fully inspectable corpus (HISTORICAL_CORPUS) has zero natural contract density (0/322),
so no held-out-eligible base program with existing relevant contracts can be established
from the evidence available to this audit. No future benchmark was authored.

## 5. Gate facts (factual; thresholds unchanged)

| gate | threshold | observed | passes |
|---|---|---|---|
| 1 recurrence | >= 3 independent historical tasks with pre-existing declaration contradicting implementation, unchecked by current checker | 0 tasks (0/5 G6 sites have any pre-existing contract) | no |
| 2 compiler-owned information | all needed facts from existing contract + program/path facts + compiler-known types/constants | compiler_known_only = no for all 5 cases | no |
| 3 pre-existing specification | every counted case's contract predates the failure | 0 counted cases | no |
| 4 density / experimental ceiling | independently author >= 8 target tasks whose base programs already contain relevant contracts | ELIGIBLE_INDEPENDENT_TARGET_SEEDS = 0; HISTORICAL_CORPUS density 0/322 | no |

All four frozen gates factually fail to pass on the observed evidence. The predeclared HOLD
paths are preserved; the GO/HOLD decision itself is Session C's and is not made here.

## 6. Blockers

- **AUTHORING_POOL host-only**: none of the five frozen authoring-pool assets are present
  (or authenticated) in this workspace export, so Parts 2/3 for that pool are limited to
  the host-only record; content-level inspection requires host access or a hash-pinned
  export of `/home/ubuntu/replay/tasks/b1`, `/home/ubuntu/replay/contexts`,
  `/home/ubuntu/replay/tasks/heldout-capability-catalog`,
  `/home/ubuntu/replay/tasks/heldout-rfc0006`, and
  `/home/ubuntu/replay/tasks/heldout-rfc0007`.
- **Host-side hash aggregation method**: the exact directory-level aggregation behind
  `RUN-TO-BASE-MAP` `base_src/base_air` values could not be reproduced locally; the
  equality of those values with the frozen SUITE-MANIFEST authoring hashes (all 64 runs)
  plus per-file hash verification against SHA256SUMS was used as the reconciliation chain.
- **Modified-function denominator**: final candidate states are supplied only for the six
  G6/G7 runs; the corpus-level modified-function set is therefore partially observed.
  The density value is 0 regardless because no function in the corpus carries any contract.
