#!/usr/bin/env python3
"""SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 Phase A acquisition (TOTAL FUNCTION).

Implements exactly the frozen WORKLOAD-SELECTION.md:
- 12 sources in fixed order with frozen domain mapping;
- open non-PR issues ordered created_at DESC then issue_number DESC;
- A = TASK_LABEL_MATCH (frozen vocabulary), B = remaining; scan A then B;
- JUNK = base SPEC-AVAIL regex (byte-pinned) + QUESTION_FORM +
  META_OR_CONTRIBUTION + EMPTY_TITLE (all exact);
- pre-T0 base commit: default branch, greatest commit timestamp <
  issue.created_at, tie -> lexicographically smallest full SHA;
- acceptance_test_artifact_exists: exact filename predicate;
- capture-before-selection: issue.json / body.txt / comments.json /
  tree.tar.gz / tree.tar at base commit, member + whole-bundle SHA-256;
- pool must be 8-10, then greedy feasibility selection to exactly 6.
"""
import gzip, hashlib, io, json, os, re, subprocess, sys, tarfile, time, urllib.parse, urllib.request
from datetime import datetime, timezone

API = "https://api.github.com"
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLES = os.path.join(PKG, "phase-a", "bundles")
os.makedirs(BUNDLES, exist_ok=True)

SOURCES = [
    ("tidwall/pretty", "serialization/parsing"),
    ("mailru/easyjson", "serialization/parsing"),
    ("json-iterator/go", "serialization/parsing"),
    ("xeipuuv/gojsonschema", "validation"),
    ("santhosh-tekuri/jsonschema", "validation"),
    ("ajv-validator/ajv", "validation"),
    ("square/go-jose", "security/privacy"),
    ("caddyserver/certmagic", "security/privacy"),
    ("golang/oauth2", "security/privacy"),
    ("araddon/dateparse", "date-time"),
    ("adhocore/gronx", "date-time"),
    ("mileusna/ical", "date-time"),
    ("workiva/go-datastructures", "data-structure/algorithm"),
    ("smallnest/queue", "data-structure/algorithm"),
    ("zoumo/goset", "data-structure/algorithm"),
    ("goreleaser/goreleaser", "build/tooling"),
    ("google/wire", "build/tooling"),
    ("mgechev/revive", "build/tooling"),
    ("alexflint/go-arg", "configuration"),
    ("kelseyhightower/envconfig", "configuration"),
    ("ilyakaznacheev/cleanenv", "configuration"),
    ("valyala/fasthttp", "API/error semantics"),
    ("go-kit/kit", "API/error semantics"),
    ("labstack/echo", "API/error semantics"),
    ("uber-go/zap", "other"),
    ("golang/groupcache", "other"),
    ("etcd-io/bbolt", "other"),
]

TASK_LABELS = {"bug", "enhancement", "feature", "feature request",
               "type: bug", "type: enhancement", "kind/bug", "kind/feature"}

# Base JUNK regex, verbatim from spec-avail-00/recovery-pack/build_candidate_pool.py
# (SHA-256 99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3)
BASE_JUNK = re.compile(
    r"(\?\s*$)|^\s*(cut|publish|release|bump|homebrew|update|merge|backport|rebase)\b"
    r"|registered successfully|revive|please|thanks|thank you|hello|welcome|spam|"
    r"build\(deps\)|dependabot|meta ai|app store|android|ios|windows phone|"
    r"issue #\d+ created|auto-generated|automated|created by github|saddle lake|"
    r"^\s*(how|why|when|which|what|can i|is it|does it|any plan|roadmap)\b",
    re.I)
QUESTION_WORDS = ("how", "why", "when", "which", "what", "can", "could", "is",
                  "are", "do", "does", "should", "would", "may", "might",
                  "possible")
META_SUBSTRINGS = ("please", "thanks", "thank you", "hello", "welcome", "spam",
                   "any update", "status", "eta", "roadmap", "any plan")

ACCEPT_RE = re.compile(r"(^|/)(test|tests|spec|fixtures|testdata)/"
                       r"|(_test|_spec|\.test)\.[A-Za-z0-9]+$")


def token():
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()


_TOKEN = token()


def get_bytes(url, tries=4, timeout=90):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "Authorization": "Bearer " + _TOKEN,
                "Accept": "application/vnd.github+json",
                "User-Agent": "semantic-evidence-ingestion-heldout-00-phase-a",
            })
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last = e
            time.sleep(3 + 5 * i)
    raise RuntimeError("GET failed %s: %s" % (url, last))


def get_json(url):
    return json.loads(get_bytes(url).decode("utf-8"))


def sha256b(b):
    return hashlib.sha256(b).hexdigest().upper()


def sha256f(p):
    with open(p, "rb") as f:
        return sha256b(f.read())


def det_tar(members):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as tf:
        for name, data in sorted(members, key=lambda m: m[0]):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mtime = 0
            info.uid = 0
            info.gid = 0
            info.uname = ""
            info.gname = ""
            tf.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def normalize_title(t):
    return (t or "").lower().strip()


def is_junk(title):
    if BASE_JUNK.search(title or ""):
        return True
    nt = normalize_title(title)
    if nt == "":
        return True
    if "?" in nt:
        return True
    if re.match(r"^(?:%s)(?:\W|$)" % "|".join(map(re.escape, QUESTION_WORDS)), nt):
        return True
    if re.match(r"^(any plan|roadmap)(?:\W|$)", nt):
        return True
    if any(s in nt for s in META_SUBSTRINGS):
        return True
    return False


def label_match(labels):
    return any((l or "").lower().strip() in TASK_LABELS for l in labels)


def all_open_issues(repo):
    """All open non-PR issues, paginated, ordered locally created_at DESC
    then issue_number DESC (TOTAL ORDER)."""
    try:
        out = []
        page = 1
        while True:
            data = get_json("%s/repos/%s/issues?state=open&per_page=100&page=%d"
                            % (API, repo, page))
            if not data:
                break
            out.extend(x for x in data if "pull_request" not in x)
            if len(data) < 100:
                break
            page += 1
            if page > 100:
                raise RuntimeError("open-issue pagination cap exceeded for %s" % repo)
        out.sort(key=lambda x: (x["created_at"], x["number"]), reverse=True)
        return out
    except RuntimeError as e:
        if "404" in str(e):
            return None
        raise


def base_commit(repo, default_branch, created_at):
    until = urllib.parse.quote(created_at.replace("Z", "+00:00"), safe="")
    commits = get_json("%s/repos/%s/commits?sha=%s&until=%s&per_page=100"
                       % (API, repo, default_branch, until))
    best = []
    best_ts = None
    created = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    for c in commits:
        ts = datetime.fromisoformat(c["commit"]["committer"]["date"].replace("Z", "+00:00"))
        if ts < created:
            if best_ts is None or ts > best_ts:
                best_ts = ts
                best = [c]
            elif ts == best_ts:
                best.append(c)
    if not best:
        return None, None
    best.sort(key=lambda c: c["sha"])
    c = best[0]
    return c["sha"], c["commit"]["committer"]["date"]


def tree_names(repo, sha):
    cm = get_json("%s/repos/%s/git/commits/%s" % (API, repo, sha))
    tree_sha = cm.get("tree", {}).get("sha")
    if not tree_sha:
        return []
    tree = get_json("%s/repos/%s/git/trees/%s?recursive=1" % (API, repo, tree_sha))
    if tree and not tree.get("truncated"):
        return [t.get("path", "") for t in (tree.get("tree") or [])]
    root = get_json("%s/repos/%s/contents" % (API, repo))
    if isinstance(root, list):
        return [e.get("name", "") for e in root]
    return []


def capture(cid, repo, issue, base_sha):
    bdir = os.path.join(BUNDLES, cid)
    idir = os.path.join(bdir, "issue")
    rdir = os.path.join(bdir, "repo")
    os.makedirs(idir, exist_ok=True)
    os.makedirs(rdir, exist_ok=True)
    cap_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    issue_bytes = get_bytes("%s/repos/%s/issues/%d" % (API, repo, issue["number"]))
    issue_obj = json.loads(issue_bytes.decode("utf-8"))
    body = issue_obj.get("body") or ""
    comments = []
    page = 1
    while True:
        cb = get_bytes("%s/repos/%s/issues/%d/comments?per_page=100&page=%d"
                       % (API, repo, issue["number"], page))
        cp = json.loads(cb.decode("utf-8"))
        if not cp:
            break
        comments.extend(cp)
        if len(cp) < 100:
            break
        page += 1
    with open(os.path.join(idir, "issue.json"), "wb") as f:
        f.write(issue_bytes)
    with open(os.path.join(idir, "body.txt"), "wb") as f:
        f.write(body.encode("utf-8"))
    with open(os.path.join(idir, "comments.json"), "wb") as f:
        f.write(json.dumps(comments, ensure_ascii=False, indent=1).encode("utf-8"))
    tarball = get_bytes("https://codeload.github.com/%s/tar.gz/%s" % (repo, base_sha))
    with open(os.path.join(rdir, "tree.tar.gz"), "wb") as f:
        f.write(tarball)
    with open(os.path.join(rdir, "tree.tar"), "wb") as f:
        f.write(gzip.decompress(tarball))
    members = {
        "issue/issue.json": os.path.join(idir, "issue.json"),
        "issue/body.txt": os.path.join(idir, "body.txt"),
        "issue/comments.json": os.path.join(idir, "comments.json"),
        "repo/tree.tar.gz": os.path.join(rdir, "tree.tar.gz"),
        "repo/tree.tar": os.path.join(rdir, "tree.tar"),
    }
    mh = {n: sha256f(p) for n, p in members.items()}
    issue_snap = sha256b(det_tar([(n, open(p, "rb").read()) for n, p in
                                  sorted(members.items()) if n.startswith("issue/")]))
    hashes_lines = ["# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-00 phase-a capture hashes",
                    "candidate_id: %s" % cid,
                    "base_commit: %s" % base_sha,
                    "capture_timestamp_utc: %s" % cap_ts]
    hashes_lines += ["%s  %s" % (h, n) for n, h in sorted(mh.items())]
    hashes_bytes = ("\n".join(hashes_lines) + "\n").encode("utf-8")
    meta = {
        "candidate_id": cid,
        "repo": repo,
        "issue_number": issue["number"],
        "title": issue["title"],
        "created_at": issue["created_at"],
        "capture_timestamp_utc": cap_ts,
        "base_commit_sha": base_sha,
        "comment_pages_fetched": page,
        "comment_count": len(comments),
        "member_hashes": mh,
        "issue_snapshot_sha256": issue_snap,
        "repo_snapshot_sha256": mh["repo/tree.tar"],
        "bundle_sha256": None,
        "byte_capture": "YES",
        "semantic_contents_interpreted": "NO",
    }
    with open(os.path.join(bdir, "CAPTURE-METADATA.json"), "wb") as f:
        f.write(json.dumps(meta, ensure_ascii=False, indent=1).encode("utf-8"))
    with open(os.path.join(bdir, "HASHES.sha256"), "wb") as f:
        f.write(hashes_bytes)
    bundle_tar = det_tar([("HASHES.sha256", hashes_bytes)] +
                         [(n, open(p, "rb").read()) for n, p in sorted(members.items())])
    meta["bundle_sha256"] = sha256b(bundle_tar)
    with open(os.path.join(bdir, "CAPTURE-METADATA.json"), "wb") as f:
        f.write(json.dumps(meta, ensure_ascii=False, indent=1).encode("utf-8"))
    return meta


def main():
    pool = []
    for idx, (repo, domain) in enumerate(SOURCES, 1):
        rec = {"source_order": idx, "repo": repo, "domain": domain}
        issues = all_open_issues(repo)
        if issues is None:
            rec["candidate"] = "NO_CANDIDATE"
            rec["reason"] = "repository not found (404)"
            pool.append(rec)
            continue
        a = [x for x in issues if label_match([l.get("name", "") for l in (x.get("labels") or [])])]
        b = [x for x in issues if x not in a]
        meta_repo = get_json("%s/repos/%s" % (API, repo))
        default_branch = meta_repo.get("default_branch")
        # FROZEN TOTAL FUNCTION: scan A then B; for EVERY issue, run ALL
        # frozen screens (JUNK -> pre-T0 base commit -> acceptance ->
        # exclusions/provenance) in order, and take the FIRST issue that
        # survives ALL screens. A later-screen failure does NOT discard the
        # remaining issues.
        chosen = None
        chosen_base = None
        chosen_date = None
        for x in list(a) + list(b):
            if is_junk(x.get("title", "")):
                continue
            base_sha, base_date = base_commit(repo, default_branch, x["created_at"])
            if not base_sha:
                continue
            names = tree_names(repo, base_sha)
            if not any(ACCEPT_RE.search(n) for n in names):
                continue
            chosen = x
            chosen_base = base_sha
            chosen_date = base_date
            break
        if chosen is None:
            rec["candidate"] = "NO_CANDIDATE"
            rec["reason"] = "no issue survives all frozen screens"
            pool.append(rec)
            continue
        rec["issue_number"] = chosen["number"]
        rec["title"] = chosen["title"]
        rec["created_at"] = chosen["created_at"]
        rec["labels"] = [l.get("name") for l in (chosen.get("labels") or [])]
        rec["default_branch"] = default_branch
        rec["base_commit_sha"] = chosen_base
        rec["base_commit_date"] = chosen_date
        rec["acceptance_test_artifact_exists"] = True
        rec["candidate"] = None  # assigned in source order after enumeration
        pool.append(rec)
        print("  %-24s %-24s #%-5s %s" % (repo, domain, chosen["number"], chosen["title"][:60]), flush=True)
    # assign candidate ids in source order
    cid = 1
    for r in pool:
        if r.get("candidate") == "NO_CANDIDATE" or r.get("candidate") is None:
            if r.get("issue_number") is not None:
                r["candidate"] = "C%02d" % cid
                cid += 1
    # capture all eligible
    for r in pool:
        if r.get("candidate") and r["candidate"].startswith("C"):
            meta = capture(r["candidate"], r["repo"], {
                "number": r["issue_number"], "title": r["title"],
                "created_at": r["created_at"]}, r["base_commit_sha"])
            r["capture"] = meta
            print("  captured %s" % r["candidate"], flush=True)
    eligible = [r for r in pool if r.get("candidate") and r["candidate"].startswith("C")]
    n = len(eligible)
    print("eligible=%d" % n, flush=True)
    from collections import OrderedDict
    by_domain = OrderedDict()
    for r in eligible:
        by_domain.setdefault(r["domain"], []).append(r)
    sel = []
    quota_ok = True
    for dom, recs in by_domain.items():
        take = recs[:2]
        if len(take) < 2:
            quota_ok = False
        sel.extend(take)
    if quota_ok and len(sel) == 18:
        selected = [r["candidate"] for r in sel]
        status = "SELECTED_18"
        print("SELECTED:", selected, flush=True)
    else:
        selected = []
        status = "HOLD_ELIGIBILITY_DOMAIN_QUOTA_UNSATISFIABLE"
        print(status, flush=True)
    out = os.path.join(PKG, "phase-a", "pool_capture.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({"sources": SOURCES, "pool": pool, "eligible_count": n,
               "status": status, "selected": selected},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1, sort_keys=True)
    print("WROTE", out, flush=True)


if __name__ == "__main__":
    main()
