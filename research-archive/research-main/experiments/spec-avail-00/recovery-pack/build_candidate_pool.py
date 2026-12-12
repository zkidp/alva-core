#!/usr/bin/env python3
"""Build the SPEC-AVAIL-00 neutral candidate manifest from public GitHub.

Selection-visible metadata ONLY:
  candidate_id, title, repo, semantic domain, created_at, artifact types,
  scope class, acceptance material exists, base-commit pin.
Issue bodies / semantic contents are NEVER read.
"""
import json, subprocess, sys, datetime
import re

REPOS = [
    # (repo, domain, domain_alt)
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


def gh(args, retries=2):
    argv = ["gh", "api"] + args
    for attempt in range(retries + 1):
        r = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        if r.returncode == 0:
            try:
                return json.loads(r.stdout)
            except Exception:
                return None
    if r.returncode != 0:
        return None


JUNK = re.compile(
    r"(\?\s*$)|^\s*(cut|publish|release|bump|homebrew|update|merge|backport|rebase)\b"
    r"|registered successfully|revive|please|thanks|thank you|hello|welcome|spam|"
    r"build\(deps\)|dependabot|meta ai|app store|android|ios|windows phone|"
    r"issue #\d+ created|auto-generated|automated|created by github|saddle lake|"
    r"^\s*(how|why|when|which|what|can i|is it|does it|any plan|roadmap)\b",
    re.I)
TASK_LABELS = {"bug", "enhancement", "feature", "improvement", "task", "tests",
               "test", "good first issue", "bug-fix"}


def main():
    out = []
    for repo, domain, _alt in REPOS:
        rec = {"candidate_id": None, "repo": repo, "semantic_domain": domain,
               "provenance_source": "https://github.com/%s" % repo}
        s = gh(["repos/%s/issues?state=open&sort=created&direction=desc&per_page=100" % repo])
        issue = None
        items = [x for x in (s if isinstance(s, list) else []) if "pull_request" not in x]
        labeled = [x for x in items
                   if any(l.get("name", "").lower() in TASK_LABELS for l in (x.get("labels") or []))]
        pool = labeled if labeled else items
        for it in pool:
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
            rec["reason"] = "no open issue found"
            out.append(rec)
            continue
        rec["issue_number"] = issue["number"]
        rec["title"] = issue["title"]
        rec["created_at"] = issue["created_at"]
        rec["labels"] = issue["labels"]
        # repo metadata
        meta = gh(["repos/%s" % repo])
        if meta:
            rec["language"] = meta.get("language")
            rec["size_kb"] = meta.get("size")
            rec["default_branch"] = meta.get("default_branch")
        # base commit pin: last commit strictly before issue creation
        until = issue["created_at"].replace("Z", "+00:00")
        commits = gh(["repos/%s/commits?until=%s&per_page=1" % (repo, until)])
        if commits and isinstance(commits, list) and commits:
            rec["base_commit_sha"] = commits[0]["sha"]
            rec["base_commit_date"] = commits[0]["commit"]["author"]["date"]
            rec["bundle_pin"] = commits[0]["sha"]
            rec["sealed"] = True
            rec["eligible"] = True
        else:
            rec["eligible"] = False
            rec["reason"] = "no base commit before issue creation"
        # full tree names at base commit (metadata only; never file contents)
        names = []
        if rec.get("base_commit_sha"):
            cm = gh(["repos/%s/git/commits/%s" % (repo, rec["base_commit_sha"])])
            tree_sha = cm.get("tree", {}).get("sha") if isinstance(cm, dict) else None
            tree = gh(["repos/%s/git/trees/%s?recursive=1" % (repo, tree_sha)]) if tree_sha else None
            if tree and isinstance(tree, dict) and not tree.get("truncated"):
                names = [t.get("path", "") for t in (tree.get("tree") or [])]
        if not names:
            root = gh(["repos/%s/contents" % repo])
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
        out.append(rec)
    # deterministic selection: one per distinct domain, bounded scope tiebreak
    seen = {}
    selected = []
    rejected = []
    by_domain = {}
    for rec in out:
        if not rec.get("eligible"):
            rejected.append(dict(rec, reject_reason="ineligible: %s" % rec.get("reason", "unknown")))
            continue
        dom = rec["semantic_domain"]
        by_domain.setdefault(dom, []).append(rec)
    for dom, recs in by_domain.items():
        recs.sort(key=lambda r: r.get("size_kb") or 10 ** 9)
        for rec in recs[1:]:
            rejected.append(dict(rec, reject_reason="duplicate semantic domain %s; bounded-scope tiebreak (larger size_kb=%s)" % (dom, rec.get("size_kb"))))
        rec = recs[0]
        if not rec.get("acceptance_material_exists"):
            rejected.append(dict(rec, reject_reason="no deterministic acceptance material detected"))
            continue
        selected.append(rec)
    # assign ids and fill rejections
    for i, rec in enumerate(selected, 1):
        rec["candidate_id"] = "C%02d" % i
    reject_idx = len(selected) + 1
    for rec in rejected:
        rec["candidate_id"] = "C%02d" % reject_idx
        reject_idx += 1
    print("selected:", [r["candidate_id"] for r in selected])
    print("rejected:", [(r.get("candidate_id"), r.get("reject_reason")) for r in rejected])
    for r in out:
        print(r["repo"], "eligible=", r.get("eligible"), "issue=", r.get("issue_number"),
              "base=", str(r.get("base_commit_sha"))[:12], "accept=", r.get("acceptance_material_exists"),
              "reason=", r.get("reason", ""))
    json.dump({"candidates": out, "selected": [r["candidate_id"] for r in selected],
               "rejected": [r["candidate_id"] for r in rejected]},
              open(sys.argv[1], "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
