#!/usr/bin/env python3
"""SPEC-AVAIL-00 Phase A v2 -- prospective candidate enumeration + byte capture.

Enumeration logic is byte-for-byte the same semantics as the verified
collector build_candidate_pool.py (recovery-pack hash
99F9686C9FD5423B0808038CEFBCC6365999C16C96FA207317D49144E9BBC6C3):
same REPOS order, same JUNK screen, same TASK_LABELS preference, same
base-commit pin rule (last commit strictly before issue creation), same
filename-only acceptance-material detection.

Difference vs the v1 collector: this tool BYTE-CAPTURES every eligible
candidate's full task bundle BEFORE any selection:
  issue/issue.json      raw GitHub issue API response bytes
  issue/body.txt        issue body text (member copy of the task brief)
  issue/comments.json   complete comment thread at capture time
  repo/tree.tar.gz      GitHub codeload archive at the frozen base commit
  repo/tree.tar         uncompressed canonical repo snapshot
  CAPTURE-METADATA.json member hashes + identity + provenance
  HASHES.sha256         all member SHA-256 + base-commit pin

Selection-visible metadata (title, domain label, created_at, base commit,
artifact classes, acceptance existence) is written to pool.json ONLY.
Issue bodies / semantic contents are never read for selection and are not
written into any selection-visible file.
"""
import gzip, hashlib, io, json, os, re, shutil, subprocess, sys, tarfile, time, urllib.parse, urllib.request
from datetime import datetime, timezone

REPOS = [
    ("arran4/golang-ical", "ranking/scheduling", None),
    ("go-co-op/gocron", "ranking/scheduling", None),
    ("dateutil/dateutil", "transformation/normalization", None),
    ("go-yaml/yaml", "transformation/normalization", None),
    ("BurntSushi/toml", "transformation/normalization", None),
    ("go-playground/validator", "validation/routing", None),
    ("validatorjs/validator.js", "validation/routing", None),
    ("scylladb/go-set", "aggregation/deduplication", None),
    ("google/diff-match-patch", "reconciliation/merge", None),
    ("go-task/task", "dependency/planning", None),
    ("cli/go-gh", "dependency/planning", None),
    ("mattn/go-sqlite3", "aggregation/deduplication", None),
]

JUNK = re.compile(
    r"(\?\s*$)|^\s*(cut|publish|release|bump|homebrew|update|merge|backport|rebase)\b"
    r"|registered successfully|revive|please|thanks|thank you|hello|welcome|spam|"
    r"build\(deps\)|dependabot|meta ai|app store|android|ios|windows phone|"
    r"issue #\d+ created|auto-generated|automated|created by github|saddle lake|"
    r"^\s*(how|why|when|which|what|can i|is it|does it|any plan|roadmap)\b",
    re.I)
TASK_LABELS = {"bug", "enhancement", "feature", "improvement", "task", "tests",
               "test", "good first issue", "bug-fix"}

API = "https://api.github.com"
OUT_ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "bundles")


def token():
    r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    return r.stdout.strip()


_TOKEN = token()


def get_bytes(url, tries=4, timeout=90):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "Authorization": "Bearer " + _TOKEN,
                "Accept": "application/vnd.github+json",
                "User-Agent": "spec-avail-00-phase-a-v2",
            })
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last = e
            code = getattr(e, "code", None)
            if code == 403 or code == 429:
                time.sleep(10 + 15 * i)
                continue
            time.sleep(3 + 3 * i)
    raise RuntimeError("GET failed %s: %s" % (url, last))


def get_json(url):
    return json.loads(get_bytes(url).decode("utf-8"))


def sha256b(b):
    return hashlib.sha256(b).hexdigest().upper()


def sha256f(p):
    with open(p, "rb") as f:
        return sha256b(f.read())


def det_tar_bytes(members):
    """Deterministic tar: sorted names, fixed mtime, no uid/gid."""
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


def main():
    pool = []
    eligible_index = 0
    for repo, _dom, _alt in REPOS:
        rec = {"repo": repo, "provenance_source": "https://github.com/%s" % repo}
        items = get_json("%s/repos/%s/issues?state=open&sort=created&direction=desc&per_page=100"
                         % (API, repo))
        items = [x for x in items if "pull_request" not in x]
        labeled = [x for x in items
                   if any(l.get("name", "").lower() in TASK_LABELS for l in (x.get("labels") or []))]
        pool_items = labeled if labeled else items
        issue = None
        for it in pool_items:
            title = it.get("title", "")
            if JUNK.search(title):
                continue
            issue = {
                "number": it["number"],
                "title": title,
                "created_at": it["created_at"],
                "labels": [l["name"] for l in (it.get("labels") or [])],
            }
            break
        if issue is None:
            rec["eligible"] = False
            rec["reason"] = "no open issue found (title screen)"
            pool.append(rec)
            continue
        rec["issue_number"] = issue["number"]
        rec["title"] = issue["title"]
        rec["created_at"] = issue["created_at"]
        rec["labels"] = issue["labels"]
        meta = get_json("%s/repos/%s" % (API, repo))
        rec["language"] = meta.get("language")
        rec["size_kb"] = meta.get("size")
        rec["default_branch"] = meta.get("default_branch")
        until = issue["created_at"].replace("Z", "+00:00")
        commits = get_json("%s/repos/%s/commits?until=%s&per_page=1"
                           % (API, repo, urllib.parse.quote(until, safe="")))
        if commits:
            rec["base_commit_sha"] = commits[0]["sha"]
            rec["base_commit_date"] = commits[0]["commit"]["author"]["date"]
            rec["bundle_pin"] = commits[0]["sha"]
            rec["eligible"] = True
        else:
            rec["eligible"] = False
            rec["reason"] = "no base commit before issue creation"
        names = []
        if rec.get("base_commit_sha"):
            cm = get_json("%s/repos/%s/git/commits/%s" % (API, repo, rec["base_commit_sha"]))
            tree_sha = cm.get("tree", {}).get("sha")
            if tree_sha:
                tree = get_json("%s/repos/%s/git/trees/%s?recursive=1" % (API, repo, tree_sha))
                if tree and not tree.get("truncated"):
                    names = [t.get("path", "") for t in (tree.get("tree") or [])]
        if not names:
            root = get_json("%s/repos/%s/contents" % (API, repo))
            if isinstance(root, list):
                names = [e.get("name", "") for e in root]
        rec["artifact_types_present"] = {
            "README": any(n.lower().startswith("readme") for n in names),
            "tests": any(n.split("/")[-1].startswith("test") or n.split("/")[-1].startswith("spec")
                         or n.split("/")[-1].endswith("_test.go") or n.split("/")[-1].endswith("_test.py")
                         or n.split("/")[-1].endswith(".test.js") or n.split("/")[-1].endswith("_test.rb")
                         for n in names),
            "docs": any("/docs/" in n or n.startswith("docs/") for n in names),
            "schema": any("/schema" in n or n.startswith("schema") or n.endswith(".schema.json") for n in names),
            "manifest": any(n.split("/")[-1] in ("go.mod", "package.json", "Cargo.toml", "setup.py", "pyproject.toml", "requirements.txt") for n in names),
            "file_count": len(names),
        }
        rec["acceptance_material_exists"] = rec["artifact_types_present"]["tests"]
        if not rec["acceptance_material_exists"]:
            rec["eligible"] = False
            rec["reason"] = "no deterministic acceptance material detected"
        if rec["eligible"]:
            eligible_index += 1
            rec["candidate_id"] = "C%02d" % eligible_index
        pool.append(rec)
        print("  %-26s eligible=%s issue=#%s base=%s accept=%s" % (
            repo, rec.get("eligible"), rec.get("issue_number", "-"),
            str(rec.get("base_commit_sha"))[:12], rec.get("acceptance_material_exists")),
            flush=True)

    # ---- byte capture of every eligible candidate ----
    captures = []
    for rec in [r for r in pool if r.get("eligible")]:
        cid = rec["candidate_id"]
        repo = rec["repo"]
        num = rec["issue_number"]
        bdir = os.path.join(OUT_ROOT, cid)
        idir = os.path.join(bdir, "issue")
        rdir = os.path.join(bdir, "repo")
        os.makedirs(idir, exist_ok=True)
        os.makedirs(rdir, exist_ok=True)
        cap_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        issue_bytes = get_bytes("%s/repos/%s/issues/%d" % (API, repo, num))
        issue_obj = json.loads(issue_bytes.decode("utf-8"))
        body = issue_obj.get("body") or ""
        comments = []
        page = 1
        while True:
            cbytes = get_bytes("%s/repos/%s/issues/%d/comments?per_page=100&page=%d" % (API, repo, num, page))
            cpage = json.loads(cbytes.decode("utf-8"))
            if not cpage:
                break
            comments.extend(cpage)
            if len(cpage) < 100:
                break
            page += 1
        with open(os.path.join(idir, "issue.json"), "wb") as f:
            f.write(issue_bytes)
        with open(os.path.join(idir, "body.txt"), "wb") as f:
            f.write(body.encode("utf-8"))
        with open(os.path.join(idir, "comments.json"), "wb") as f:
            f.write(json.dumps(comments, ensure_ascii=False, indent=1).encode("utf-8"))
        base = rec["base_commit_sha"]
        tarball = get_bytes("https://codeload.github.com/%s/tar.gz/%s" % (repo, base))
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
        member_hashes = {name: sha256f(path) for name, path in members.items()}
        issue_snapshot_sha = sha256b(det_tar_bytes([(n, open(p, "rb").read()) for n, p in [
            ("issue/issue.json", members["issue/issue.json"]),
            ("issue/body.txt", members["issue/body.txt"]),
            ("issue/comments.json", members["issue/comments.json"]),
        ]]))
        meta = {
            "candidate_id": cid,
            "repo": repo,
            "issue_number": num,
            "title": rec["title"],
            "created_at": rec["created_at"],
            "capture_timestamp_utc": cap_ts,
            "base_commit_sha": base,
            "base_commit_date": rec["base_commit_date"],
            "comment_pages_fetched": page,
            "comment_count": len(comments),
            "member_hashes": member_hashes,
            "issue_snapshot_sha256": issue_snapshot_sha,
            "repo_snapshot_sha256": member_hashes["repo/tree.tar"],
            "bundle_sha256": None,
            "bundle_archive_members": sorted(list(members) + ["HASHES.sha256"]),
            "byte_capture": "YES",
            "semantic_contents_interpreted": "NO",
        }
        meta_bytes = json.dumps(meta, ensure_ascii=False, indent=1).encode("utf-8")
        hashes_lines = ["# SPEC-AVAIL-00 phase-a-v2 capture hashes",
                        "candidate_id: %s" % cid,
                        "base_commit: %s" % base,
                        "capture_timestamp_utc: %s" % cap_ts]
        hashes_lines += ["%s  %s" % (h, n) for n, h in sorted(member_hashes.items())]
        hashes_bytes = ("\n".join(hashes_lines) + "\n").encode("utf-8")
        with open(os.path.join(bdir, "CAPTURE-METADATA.json"), "wb") as f:
            f.write(meta_bytes)
        with open(os.path.join(bdir, "HASHES.sha256"), "wb") as f:
            f.write(hashes_bytes)
        # Canonical bundle archive = deterministic tar of the CONTENT members
        # (HASHES.sha256 + issue/ + repo/). CAPTURE-METADATA.json is a derived
        # record and is excluded so bundle_sha256 is not self-referential.
        bundle_tar = det_tar_bytes(
            [("HASHES.sha256", hashes_bytes)] +
            [(n, open(p, "rb").read()) for n, p in sorted(members.items())])
        meta["bundle_sha256"] = sha256b(bundle_tar)
        with open(os.path.join(bdir, "CAPTURE-METADATA.json"), "wb") as f:
            f.write(json.dumps(meta, ensure_ascii=False, indent=1).encode("utf-8"))
        captures.append(meta)
        print("  captured %s issue=%s comments=%d pages=%d tree=%s" % (
            cid, rec["issue_number"], len(comments), page, base[:12]), flush=True)

    out = {"pool": pool, "captures": captures,
           "capture_root": OUT_ROOT,
           "capture_completed_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pool_capture_v2.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=True)
    print("WROTE", out_path, flush=True)
    print("eligible=%d selected_pool_size=%d" % (
        sum(1 for r in pool if r.get("eligible")), len(captures)), flush=True)


if __name__ == "__main__":
    main()
