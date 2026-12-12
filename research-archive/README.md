# ALVA research archive

This directory is the public evidence archive for the ALVA research line (August 5 – December 2, 2026). The line is **closed**: no further model runs, compiler features or prototypes are planned. See [`research-main/STATUS.md`](research-main/STATUS.md) for the closing status.

- Retrospective (English): [`retrospective/en.md`](retrospective/en.md)
- 复盘全文（中文）: [`retrospective/zh.md`](retrospective/zh.md)
- Chapter → evidence map: [`INDEX.md`](INDEX.md)
- Where every directory came from (repository, branch, commit): [`MANIFEST.json`](MANIFEST.json)
- What was changed for privacy, with original and new hashes: [`REDACTIONS.md`](REDACTIONS.md), [`REDACTIONS.json`](REDACTIONS.json)
- What was left out or moved to Zenodo: [`EXCLUSIONS.md`](EXCLUSIONS.md)
- Third-party material: [`THIRD-PARTY.md`](THIRD-PARTY.md)

## Headline

Across preregistered controlled studies on ALVA and on real open-source repositories, the central hypothesis — that a dedicated AI-native language and a transactional semantic-graph editing interface outperform strong text-based coding-agent workflows — **was not supported**. Every frozen study, negative or mixed result, incident and hash manifest is preserved as it was.

## Layout

Each top-level directory is an unmodified snapshot (apart from the redactions listed in `REDACTIONS.md`) of one source repository at one pinned commit. Original directory structures are kept, so relative links and hash manifests inside each snapshot still work.

| Directory | Source |
|---|---|
| `research-main/` | `alva-research` main, final state (Dec 2) — FORMAL-72, CONFIRMATORY-01, language evidence, spec studies, SYNTAX-01, SCALE-01, governance |
| `research-p1p4/` | `alva-research` branch with SS1–SS3, the September mechanism studies, P1-TRANSFER and the representation/budget audits |
| `research-egts/` | Evidence-gated task sufficiency (3,240 runs) and normative-boundary eligibility |
| `research-nb-replication/`, `research-nb-availability/`, `research-sei/`, `research-sei-heldout/`, `research-spec-actionability/`, `research-stdlib/` | Specification-availability and language side lines |
| `lang-initial/` | First text-vs-structured comparison and the two-model replication (`alva-lang`) |
| `private-interface-arch/`, `private-e5-report/` | E3/E4/E5 interface-architecture studies, previously private |
| `core-research/` | `alva-core` research benchmarks P24–P38, RDR-01/02 and the November interface comparisons |
| `scale-01-sealed/` | The 18 sealed SCALE-01 tasks, reference patches and hidden verifiers, now unsealed |
| `research-main/studies/scale-01/_unmerged-local-draft/` | An earlier SCALE-01 audit line that was never merged into the official record (kept for transparency; see retrospective §8) |

## Raw data

Raw model sessions, provider responses, session state, files larger than 500 KB and SCALE-01 provider receipts are **not** in Git. They are published as a separate Zenodo record: [doi:10.5281/zenodo.25134961](https://doi.org/10.5281/zenodo.25134961). `EXCLUSIONS.md` summarizes them; `EXCLUSIONS.json.gz` lists every moved file with its SHA-256.

## Reproducibility limits

- Derived analyses can be recomputed from the files here. End-to-end reruns additionally need the pinned toolchains, container images and model providers recorded in each study's freeze files; several model versions are no longer available.
- Files listed in `REDACTIONS.md` no longer match the hashes recorded in the original freeze manifests. Their original hashes are recorded; originals are available from the author on request.
- Most tasks, verifiers and audits were written by AI coding agents under the author's rules. This is a structural limit on independence and is discussed in the retrospective (§10).

## Licenses

- Code and scripts: Apache-2.0 (the repository's [`LICENSE`](../LICENSE)).
- Documents, data and derived results in this directory: CC BY 4.0 ([`LICENSE-DATA`](LICENSE-DATA)).
- Third-party material keeps its original license; see [`THIRD-PARTY.md`](THIRD-PARTY.md).
