# Prompt isolation and tool documentation

These prompts were written in an independently assigned agent session. The
session received the tool-documentation assignment and its reading restrictions,
without concrete maintenance tasks or task outcomes. No model API was called.

The author read only the repository `AGENTS.md`, the WP3 section of
`studies/scale-01/EXECUTION-PLAN.md`, `studies/scale-01/PROTOCOL-DRAFT.md`, and
the following runner implementation files:

- `text_sources.py`
- `regex_search.py`
- `navigation.py`
- `plain_reply.py`
- `shared_pipeline.py`

The author also received interface descriptions directly from the runner
implementer and the shared language-reference path from the coordinating agent.
The language-reference file was hashed as bytes without reading its content.
Its deterministic source is recorded in `language-reference.json`: normalize
CRLF to LF and otherwise preserve bytes, matching the canonical Git blob.
The canonical reference has 3862 bytes and SHA256
`b5a4d55c994c8346c6cebdeb1f8266978417ca226caa2433ef6bddea1261cb4c`.
All arms must receive those same canonical bytes through `read_language` and
the shared pagination and byte-accounting path. This normalization changes no
language content and makes reference delivery identical on Windows and Linux.

The author did not read concrete task texts, task cards, task identifiers and
outcomes, patches, validators, task trajectories, task draws, qualification or
replay evidence, result JSON, reference solutions, or private materials. The
protocol's general study design was available; no task-specific material was.
No repository-wide search, status, diff, qualification, or replay was performed
by this author.

`common.txt` supplies identical instructions to all arms. Append exactly one
of `T0.txt`, `T1.txt`, or `N.txt`, separated by one newline. Tool schemas supply
the exact JSON structures. The arm files document only available operations,
argument semantics, pagination, edit submission, and publication. They contain
no task examples, task-specific locations, search strategies, or solution
recipes. All prompt files use LF line endings. The shared language reference
has the same line-ending normalization for every arm.

This document records the isolation boundary and tool-documentation process;
it contains no personal authorship identity or task-provenance ledger.
