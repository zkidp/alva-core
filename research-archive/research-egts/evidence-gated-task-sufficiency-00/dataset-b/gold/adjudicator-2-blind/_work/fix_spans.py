import json, os

BASE = r"%USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold"
MANIFEST = os.path.join(BASE, "blind-package", "B-ORIGINAL-INPUT-MANIFEST.json")
WORK = os.path.join(BASE, "adjudicator-2-blind", "_work")

with open(MANIFEST, encoding="utf-8") as f:
    manifest = json.load(f)
recs = {r["workload_id"]: r for r in manifest["records"]}

# (wid, obligation_id, span_index, start_marker, end_marker) -> replace span with body[start..end+len(end)]
FIXES = [
    ("B001", "B001-O1", 0, "splits query-parameter pairs on both ampersands and semicolons.", "splits query-parameter pairs on both ampersands and semicolons."),
    ("B004", "B004-O1", 0, "I noticed the generated `*.twirp.go` files have:", "import models1 \"github.com/lrstanley/spectrograph/internal/models\""),
    ("B006", "B006-O5", 1, "type Error interface {", "Unwrap() error"),
    ("B006", "B006-O8", 0, "Errorf is a 1:1 implementation of fmt.Errorf with the difference being that", "enriched."),
    ("B006", "B006-O8", 1, "Changes from v1: Errorf will no longer return either a caused based error", "traced."),
    ("B006", "B006-O12", 0, "What I would like to propose is the following:", "What I would like to propose is the following:"),
    ("B007", "B007-O1", 0, "What happens? `errorx.Decorate` returns an error with the following properties:", "What happens? `errorx.Decorate` returns an error with the following properties:"),
    ("B011", "B011-O1", 0, "I got the error message:", "Delve`"),
    ("B018", "B018-O1", 0, "We have the `disableRequestLogging` flag already but the user to replicate the same feature and change the log message should:", "We have the `disableRequestLogging` flag already but the user to replicate the same feature and change the log message should:"),
    ("B026", "B026-O3", 0, "Possible solutions", "avoid."),
    ("B031", "B031-O1", 1, "For organizations with security policies that mandate least-privilege tokens, this is a non-starter, and forces teams to either:", "For organizations with security policies that mandate least-privilege tokens, this is a non-starter, and forces teams to either:"),
    ("B031", "B031-O3", 0, "Enable less permissive scopes to avoid an attack vector", "CI_JOB_TOKEN` (#34320)"),
    ("B032", "B032-O1", 1, "`SetInMap` writes into that same map while holding the write lock.", "tolerate."),
    ("B036", "B036-O1", 0, "should not be marked safe when it would convert a non-docstring into a docstring", "behavior."),
    ("B036", "B036-O2", 0, "should not be marked safe when it would convert a non-docstring into a docstring", "behavior."),
    ("B037", "B037-O1", 0, "**Output:**", "**Expected output:**"),
    ("B040", "B040-O2", 0, "With `go tool pprof` on Go 1.17 I see:", "9511ffe0bf69)"),
    ("B056", "B056-O2", 1, "TL;DR, change code to", "return home, nil"),
    ("B059", "B059-O2", 2, "4) Hexadecimal digit-sequence", "0xa.bp10"),
    ("B079", "B079-O1", 1, "- `putIfAbsent`", "- etc."),
    ("B084", "B084-O1", 1, "The output was:", "Hijri Date: 0/12/25"),
    ("B084", "B084-O2", 0, "While it should have been:", "Hijri Date: -1/12/25"),
    ("B087", "B087-O1", 1, "When using the 2 additional ignore elements", "correct mocked time."),
    ("B087", "B087-O3", 0, "I see 3 possibilities (maybe more?):", "just like the `datetime` package"),
    ("B089", "B089-O1", 1, "`croniter_range`'s termination test compares wall-clock readings", "**both** directions:"),
    ("B089", "B089-O2", 1, "under which `croniter_range(a, b)` should yield a value outside `[a, b]`.", "under which `croniter_range(a, b)` should yield a value outside `[a, b]`."),
    ("B096", "B096-O1", 0, "spacetime('2023-03-12T01:39:00-08:00').goto('America/Los_Angeles').time()", "expected `1:39am`."),
    ("B100", "B100-O2", 1, "I would like to propose introduction of two doctrine types to handle time zones:", "carbontz_immutable"),
    ("B101", "B101-O1", 0, "Chronic.parse(\"five years after 11 May 2017\")", "nil:NilClass"),
    ("B111", "B111-O1", 1, "`CAS ` deprecated", "(same file)"),
    ("B112", "B112-O1", 0, "lifecycle hook is running one by one.", "start/stop timeout."),
    ("B112", "B112-O2", 1, "can we add a option to make hook run in specific parallelism n.", "fx.ParallelHooks(n), ...)`"),
    ("B112", "B112-O2", 2, "No, default is 1", "behaviour change with existing code."),
    ("B113", "B113-O1", 1, "Furthermore, missing entries", "(which is unlikely but not impossible)."),
    ("B115", "B115-O1", 1, "I noticed the following code works fine:", "err := c.Ping()"),
    ("B118", "B118-O1", 0, "CoreDNS can serve DNS over QUIC, but it cannot currently forward queries to a DoQ resolver.", "no DoQ connection path."),
    ("B120", "B120-O1", 0, "What did you see instead?", "Memory metrics are NOT updated."),
    ("B120", "B120-O2", 0, "What did you expect to see?", "That memory metrics were being updated"),
    ("B121", "B121-O2", 1, "} else if (typeof globalThis !== \"undefined\") { /* QuickJS */", "$global = this;"),
    ("B123", "B123-O1", 1, "Got:", "? p/s"),
    ("B123", "B123-O2", 0, "Expected:", "? p/s"),
    ("B133", "B133-O1", 1, "On Friday, our uploads of gpg signed content stopped with", "invalid PGP signature: EOF)"),
    ("B142", "B142-O1", 1, "The consequence of this is that you can issue JWT for", "doesn't look right."),
    ("B142", "B142-O2", 0, "The naive solution looks quite simple: replace [this](", ") conditional operator with just `issuedDate = time.Now()`."),
    ("B145", "B145-O2", 1, "It would be nice if go-keyring would support dh-ietf1024-sha256-aes128-cbc-pkcs7 as well as defined in here:", "ch07s03.html"),
    ("B152", "B152-O1", 0, "The following \"classic\" markdown [1]", "link</a></p>"),
    ("B154", "B154-O2", 0, "The following selector matches only <a> elements that directly contain an <img> child:", "a:has(> img)`"),
    ("B156", "B156-O2", 0, "NamespaceURI: http://www.w3.org/1999/xlink", "Data: href"),
    ("B158", "B158-O1", 1, "Note that I don't mean I need the operator right now.", "interests in the new operator."),
    ("B160", "B160-O1", 0, "Versions, such as the following", "are treated as \"valid\"."),
    ("B160", "B160-O2", 0, "The Readme of `go-version` explicitly says", "I would treat this as a bug."),
    ("B169", "B169-O1", 0, "it will return an exception when an object was", "in the body."),
    ("B171", "B171-O1", 1, "`3.25.50` and get a `Type instantiation is excessively deep and possibly infinite.` error when defining a recursive type using `$ZodPipe`.", "`3.25.50` and get a `Type instantiation is excessively deep and possibly infinite.` error when defining a recursive type using `$ZodPipe`."),
    ("B172", "B172-O1", 1, "It returns the following output:", "true false"),
    ("B173", "B173-O2", 2, "1. A future capability of Jakarta Validation", "2. A Jakarta sister project"),
    ("B175", "B175-O1", 1, "I am trying to detect the MIME type of a .doc file, and the result I get is of type", "application/vnd.ms-powerpoint"),
    ("B177", "B177-O2", 2, "As for the name, \"merge\" seems natural", "arrays and maps."),
    ("B178", "B178-O1", 0, "**Output**", "fullFormats.int32"),
    ("B178", "B178-O2", 0, "**What results did you expect?**", "const { int32 } = fullFormats"),
    ("B178", "B178-O3", 0, "I believe the resolution should be done in multiple steps:", "`fastFormats`, etc."),
    ("B179", "B179-O2", 0, "`axe.run()` should not report a `button-name` violation for the internal `<button>` used by a customizable `<select>`", "should treat them as inapplicable, not as a naming violation."),
    ("B182", "B182-O1", 0, "User variables and functions will shadow these standard ones", "expressions for that environment."),
    ("B186", "B186-O1", 0, "However, `transform` does not export the transform variable", "custom transformations."),
]

files = {}
for fn in sorted(os.listdir(WORK)):
    if not fn.endswith(".json") or fn == "assemble.py":
        continue
    with open(os.path.join(WORK, fn), encoding="utf-8") as f:
        d = json.load(f)
    files[fn] = d
    for wid in d:
        recs.setdefault(wid, {})

applied = 0
for wid, oid, idx, start, end in FIXES:
    body = recs[wid]["authoritative_evidence"]["body"]
    s = body.index(start)
    e = body.index(end, s) + len(end)
    new_text = body[s:e]
    assert new_text in body, wid
    # locate the decision file containing this record
    for fn, d in files.items():
        if wid in d:
            cand = d[wid]["candidate_obligations"][:]
            for c in cand:
                if c["obligation_id"] == oid:
                    c["evidence_spans"][idx]["exact_text"] = new_text
                    applied += 1
            break

for fn, d in files.items():
    with open(os.path.join(WORK, fn), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
print("applied", applied, "of", len(FIXES))
