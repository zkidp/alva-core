# Task: T04 — Library catalog: derived category field on book records

> CONFIRMATORY-01 held-out suite · Wave 2 · Shape: record/schema evolution.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic library-catalog module
(`t04.library`). Book records have an `id`, a `title`, and a `pages` count.
Books are created through a `mk_book` helper and in one inline record
construction inside the scenario fixture. The module exposes two public
behaviors:

- `find(books, id)` reports a book: `FOUND <id> <pages>`, or
  `MISSING <id>` when no book matches;
- `catalog(books)` prints one line per book (`CAT <id> <pages>`) followed by
  `TOTAL <n>`.

The program is driven by the environment variable `T04_SCENARIO` and prints
deterministic lines.

## Required change

Evolve the book record with a **derived category field**: every book record
must carry a `category` computed from its `pages` count:

```text
pages < 100        -> "short"
100 <= pages < 400 -> "standard"
pages >= 400       -> "long"
```

The category must be stored on the record, so **every construction site**
must populate it consistently with this rule — `mk_book` and the inline
construction site alike. The `catalog` projection must include the category:
`CAT <id> <category> <pages>` per book, still followed by `TOTAL <n>`.

`find` must keep its exact output (`FOUND <id> <pages>` / `MISSING <id>`),
and the `TOTAL <n>` line and empty behavior (`TOTAL 0`) must not change.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T04_SCENARIO` and checks exact output lines: preserved find behavior,
catalog lines with the correct derived category at every construction site
(including the inline site and the boundary counts 95 and 100), and the
empty behavior.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
