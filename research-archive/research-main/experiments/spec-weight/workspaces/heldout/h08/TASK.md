# Task: H08 — Snapshot store: persistence protocol evolution with derived integrity metadata

> Held-out RFC-0005 suite · Shape: Persistence/schema (2/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic snapshot store (single
module `h08.snapshot`). It persists a key/value file under
`<root>/snapshot.txt`:

```text
payload=<text>
```

`save(root, payload)` writes the file; `load(root)` reads it back and returns
the payload. The program is driven by `H08_SCENARIO` / `H08_ROOT` /
`H08_PAYLOAD` environment variables and prints deterministic lines.

## Required change

Evolve the **persistence protocol** by adding derived integrity metadata — a
`checksum` line computed from the payload — while keeping the business state
**unchanged** (the checksum is not a business field):

```text
payload=<text>
checksum=<sha256(payload)>
```

Requirements:

- `save` writes the payload line **and** a derived `checksum` line
  (`sha256` of the payload);
- `load` validates the checksum: a mismatch must fail with an explicit error
  whose text starts with `E_H08_CHECKSUM:`;
- v1 files (payload line only, no checksum) must still load correctly
  (backward compatibility);
- loading a v1 file and then saving it must **upgrade on write** (the saved
  file gains the checksum line);
- malformed persistence (duplicate payload line, duplicate checksum line,
  missing payload) must fail with an explicit error whose text starts with
  `E_H08_MALFORMED:`;
- the application-visible state must not expose the checksum, and the
  observable projection (`PAYLOAD=...`) must be unchanged.

## Verification

The hidden verifier drives the compiled program through scenarios with seeded
files: normal save/load, v1-format compatibility, upgrade-on-write,
checksum-mismatch rejection, malformed-file rejection, and projection
stability.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
