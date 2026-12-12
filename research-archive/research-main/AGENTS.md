# ALVA evaluation agent guide

This repository is the evidence and reproducibility source for ALVA studies.
It is planned to become `alva-evals`; until that migration is approved, its
authoritative remote remains `zkidp/alva-research`.

## Reproducibility first

- Treat frozen protocols, schedules, manifests, results, hashes, denominators,
  and outcome definitions as immutable.
- Never change an observed outcome, gate, exclusion rule, or denominator after
  freeze to improve a narrative.
- Derived analysis must be deterministic and traceable to frozen inputs.
- Pin the evaluated `alva-core` control and treatment revisions by exact commit
  SHA. Do not maintain another compiler copy here.
- Record commands, tool versions, expected outputs, and checksums needed for
  replay.

## Repository boundary

Do not add manuscript sources, author/provenance ledgers, credentials, private
raw sessions, reviewer notes, or held-out material. Temporary private visibility
does not undo prior public exposure or make a later release safe by itself:
audit study names, counts, wording, metadata, paths, and Git history before
publication.

The current root-level frozen studies must not be rearranged merely for layout.
New studies should start under `studies/<study-id>/` with a study README,
protocol, manifests, derived outputs, and analysis separated from one another.

## Changes and verification

- Make corrections additively: document an erratum or new derived version
  rather than silently rewriting frozen evidence.
- Keep shared analysis code under `analysis/` and schemas under `schemas/` when
  introduced.
- Before committing, run the study-specific replay/checksum commands and review
  the diff for identity leakage and accidental frozen-file changes.
