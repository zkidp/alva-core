#!/usr/bin/env python3
"""Metadata-only Dataset B source-universe audit.

Resolves repository identity (GitHub numeric id + canonical full name +
redirect status) for the proposed Dataset B universe (24 repos x 9 domains
= 216), then checks:
  - 216/216 resolved with unique ids
  - proposed ids intersect frozen Dataset A ids = EMPTY
  - proposed ids intersect prior evidence ids = EMPTY
  - unresolved-prior-token exact-name guard (mileusna/ical)
NO issue metadata is read.
"""

import hashlib
import json
import os
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_RAW = os.path.join(ROOT, "dataset-b", "SOURCE-UNIVERSE-RAW.json")
OUT_DOC = os.path.join(ROOT, "dataset-b", "SOURCE-UNIVERSE-AUDIT.md")
FROZEN_A = os.path.join(ROOT, "SOURCE-IDENTITY-AUDIT.json")

USER_AGENT = "alva-research-source-identity-audit/0.2 (metadata-only)"
ID_RE = re.compile(r'octolytics-dimension-repository_id" content="(\d+)"')

B_UNIVERSE = {
    "serialization/parsing": [
        "klauspost/compress", "dsnet/compress", "mikefarah/yq", "itchyny/gojq",
        "tdewolff/minify", "tdewolff/parse", "yuin/goldmark", "gomarkdown/markdown",
        "russross/blackfriday", "pmezard/go-difflib", "sergi/go-diff",
        "andybalholm/cascadia", "antchfx/htmlquery", "antchfx/xmlquery",
        "antchfx/xpath", "dlclark/regexp2", "masterminds/semver",
        "hashicorp/go-version", "coreos/go-semver", "blang/semver",
        "golang/text", "cockroachdb/apd", "shopspring/decimal", "microcosm-cc/bluemonday",
    ],
    "validation": [
        "envoyproxy/protoc-gen-validate", "stoplightio/spectral",
        "marshmallow-code/marshmallow", "keleshev/schema", "pyeve/cerberus",
        "jquense/yup", "colinhacks/zod", "ianstormtaylor/superstruct",
        "hibernate/hibernate-validator", "jakartaee/validation",
        "gabriel-vasile/mimetype", "h2non/filetype", "go-validator/validator",
        "antonmedv/expr", "ajv-validator/ajv-formats", "dequelabs/axe-core",
        "go-openapi/validate", "getkin/kin-openapi", "google/cel-spec",
        "gookit/filter", "fge/json-schema-validator", "Keats/validator",
        "python-jsonschema/check-jsonschema", "ajv-validator/ajv-keywords",
    ],
    "security/privacy": [
        "golang/crypto", "ProtonMail/gopenpgp", "ProtonMail/go-crypto",
        "cloudflare/cfssl", "letsencrypt/pebble", "bettercap/bettercap",
        "projectdiscovery/nuclei", "projectdiscovery/httpx", "quic-go/quic-go",
        "sigstore/sigstore", "sigstore/rekor", "sigstore/fulcio",
        "notaryproject/notation", "gorilla/securecookie", "alexedwards/argon2id",
        "coreos/go-oidc", "dexidp/dex", "keycloak/keycloak", "ory/hydra",
        "ory/fosite", "google/certificate-transparency-go", "mholt/acmez",
        "auth0/go-jwt-middleware", "zalando/go-keyring",
    ],
    "date-time": [
        "fitnr/convertdate", "benbjohnson/clock", "myusuf3/delorean",
        "adamchainz/time-machine", "spulec/freezegun", "bear/parsedatetime",
        "kiorky/croniter", "vercel/ms", "sindresorhus/pretty-ms",
        "EvanHahn/HumanizeDuration.js", "ThreeTen/threetenbp",
        "ThreeTen/threeten-extra", "olebedev/when", "xhit/go-str2duration",
        "rickb777/date", "rickb777/period", "moment/moment-timezone",
        "spencermountain/spacetime", "chronotope/chrono", "time-rs/time",
        "chronotope/chrono-tz", "nodatime/nodatime", "briannesbitt/Carbon",
        "mojombo/chronic",
    ],
    "data-structure/algorithm": [
        "deckarep/golang-set", "dghubble/trie", "openacid/slim", "ef-ds/deque",
        "panjf2000/ants", "spaolacci/murmur3", "cespare/xxhash", "zeebo/xxh3",
        "dgryski/go-farm", "networkx/networkx", "armon/go-radix",
        "golang/exp", "gonum/gonum", "jab/bidict", "js-sdsl/js-sdsl",
        "lemire/FastPriorityQueue.js", "vigna/fastutil", "jgrapht/jgrapht",
        "google/guava", "carrotsearch/hppc", "eclipse/eclipse-collections",
        "hashicorp/go-immutable-radix", "hashicorp/golang-lru", "allegro/bigcache",
    ],
    "build/tooling": [
        "cli/cli", "helm/helm", "argoproj/argo-cd", "hashicorp/packer",
        "containers/buildah", "containers/skopeo", "evanw/esbuild",
        "swc-project/swc", "rhysd/actionlint", "renovatebot/renovate",
        "gohugoio/hugo", "dominikh/go-tools", "mvdan/gofumpt", "psf/black",
        "astral-sh/ruff", "prettier/prettier", "biomejs/biome",
        "bitfield/script", "google/pprof", "google/gops",
        "uber-go/automaxprocs", "docker/cli", "bazelbuild/bazel",
        "kubernetes/kubernetes",
    ],
    "configuration": [
        "creasty/defaults", "go-ini/ini", "go-gcfg/gcfg", "zclconf/go-cty",
        "hjson/hjson-go", "kubernetes-sigs/yaml", "ghodss/yaml",
        "google/go-jsonnet", "jessevdk/go-flags", "alecthomas/kingpin",
        "namsral/flag", "mitchellh/go-homedir", "peterbourgon/ff",
        "drone/envsubst", "a8m/envsubst", "toml-lang/toml", "json5/json5",
        "adrg/xdg", "twpayne/go-xdg", "golobby/container", "gobwas/glob",
        "mattn/go-zglob", "hashicorp/go-envparse", "golobby/config",
    ],
    "API/error semantics": [
        "gorilla/mux", "gorilla/handlers", "connectrpc/connect-go",
        "twitchtv/twirp", "go-kratos/kratos", "juju/errors", "joomcode/errorx",
        "grpc-ecosystem/go-grpc-middleware", "go-openapi/runtime",
        "go-openapi/errors", "kataras/iris", "gobuffalo/buffalo", "beego/beego",
        "go-swagger/go-swagger", "oapi-codegen/oapi-codegen", "tokio-rs/axum",
        "actix/actix-web", "fastapi/fastapi", "pallets/flask",
        "expressjs/express", "fastify/fastify", "koajs/koa",
        "eclipse-ee4j/jersey", "spring-projects/spring-boot",
    ],
    "other": [
        "gofrs/uuid", "bwmarrin/snowflake", "patrickmn/go-cache",
        "coocood/freecache", "mongodb/mongo-go-driver", "lib/pq", "gocql/gocql",
        "grafana/loki", "open-telemetry/opentelemetry-go", "apex/log",
        "uber-go/atomic", "uber-go/fx", "golang/glog", "shirou/gopsutil",
        "dustin/go-humanize", "bradfitz/gomemcache", "etcd-io/etcd",
        "hashicorp/consul", "coredns/coredns", "Masterminds/sprig",
        "census-instrumentation/opencensus-go", "gopherjs/gopherjs",
        "schollz/progressbar", "cheggaaa/pb",
    ],
}


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest().upper()


def http_get(url, follow_redirects=True, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    if follow_redirects:
        op = urllib.request.build_opener()
    else:
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        op = urllib.request.build_opener(NoRedirect)
    return op.open(req, timeout=timeout)


def resolve_html(slug):
    rec = {"slug": slug, "status": "PENDING"}
    try:
        resp = http_get("https://github.com/" + slug, follow_redirects=False)
        rec["http_status"] = resp.status
        if resp.status in (301, 302, 303, 307, 308):
            loc = resp.headers.get("Location", "")
            canonical = loc.replace("https://github.com/", "").rstrip("/")
            if "/" not in canonical:
                rec["status"] = "REDIRECT_UNPARSEABLE"
                return rec
            rec["redirect_or_alias_status"] = "REDIRECT"
            rec["canonical_full_name"] = canonical
        elif resp.status == 200:
            rec["redirect_or_alias_status"] = "NONE"
            rec["canonical_full_name"] = slug
        else:
            rec["status"] = "HTTP_%d" % resp.status
            return rec
    except urllib.error.HTTPError as e:
        rec["http_status"] = e.code
        if e.code == 404:
            rec["status"] = "MISSING"
            return rec
        if e.code in (301, 302, 303, 307, 308):
            loc = e.headers.get("Location", "")
            canonical = loc.replace("https://github.com/", "").rstrip("/")
            if "/" not in canonical:
                rec["status"] = "REDIRECT_UNPARSEABLE"
                return rec
            rec["redirect_or_alias_status"] = "REDIRECT"
            rec["canonical_full_name"] = canonical
        elif e.code in (429, 500, 502, 503, 504):
            raise
        else:
            rec["status"] = "HTTP_ERROR_%d" % e.code
            return rec
    for attempt in range(3):
        try:
            html = http_get("https://github.com/" + rec["canonical_full_name"]).read().decode("utf-8", "replace")
            m = ID_RE.search(html)
            rec["repository_id"] = int(m.group(1)) if m else None
            rec["status"] = "RESOLVED" if m else "ID_NOT_FOUND"
            return rec
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(45)
                continue
            rec["status"] = "HTML_ERROR_%d" % e.code
            return rec
        except Exception:
            rec["status"] = "HTML_FETCH_FAILED"
            return rec
    return rec


def resolve_api(slug):
    rec = {"slug": slug}
    try:
        resp = http_get("https://api.github.com/repos/" + slug, follow_redirects=False)
        rec["http_status"] = resp.status
        if resp.status == 200:
            data = json.loads(resp.read())
            rec["repository_id"] = data.get("id")
            rec["canonical_full_name"] = data.get("full_name") or slug
            rec["redirect_or_alias_status"] = "NONE"
            rec["status"] = "RESOLVED_API"
            rec["api_remaining"] = resp.headers.get("X-RateLimit-Remaining")
            return rec
        if resp.status in (301, 302, 303, 307, 308):
            canonical = resp.headers.get("Location", "").replace("https://api.github.com/repos/", "").rstrip("/")
            rec["redirect_or_alias_status"] = "REDIRECT"
            rec["canonical_full_name"] = canonical
        else:
            rec["status"] = "API_HTTP_%d" % resp.status
            return rec
    except urllib.error.HTTPError as e:
        rec["http_status"] = e.code
        if e.code == 404:
            rec["status"] = "MISSING"
            return rec
        if e.code in (301, 302, 303, 307, 308) and e.headers:
            canonical = e.headers.get("Location", "").replace("https://api.github.com/repos/", "").rstrip("/")
            rec["redirect_or_alias_status"] = "REDIRECT"
            rec["canonical_full_name"] = canonical
        elif e.code in (429, 500, 502, 503, 504):
            raise
        else:
            rec["status"] = "API_ERROR_%d" % e.code
            return rec
    try:
        follow = http_get("https://api.github.com/repos/" + rec["canonical_full_name"])
        data = json.loads(follow.read())
        rec["repository_id"] = data.get("id")
        rec["status"] = "RESOLVED_API"
        rec["api_remaining"] = follow.headers.get("X-RateLimit-Remaining")
    except Exception as e:
        rec["status"] = "API_FOLLOW_FAILED"
        rec["error"] = str(e)
    return rec


def main():
    tasks = []
    for domain, repos in B_UNIVERSE.items():
        for order, repo in enumerate(repos, start=1):
            tasks.append({"domain": domain, "order": order, "slug": repo})

    recs = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(resolve_html, t["slug"]) for t in tasks]
        for fut, t in zip(futs, tasks):
            try:
                r = fut.result()
            except Exception as e:
                r = {"slug": t["slug"], "status": "FAILED", "error": str(e)}
            r.update({"domain": t["domain"], "order": t["order"]})
            recs.append(r)
            time.sleep(0.4)

    # API resume for unresolved
    for r in recs:
        if r.get("repository_id") is None and r.get("status") != "MISSING":
            try:
                api = resolve_api(r["slug"])
                if api.get("status") == "RESOLVED_API":
                    r.update({k: v for k, v in api.items() if k != "slug"})
                else:
                    r.update({k: v for k, v in api.items() if k != "slug"})
            except Exception as e:
                r["status"] = "FAILED"
                r["error"] = str(e)
            time.sleep(0.3)

    # paced HTML resume for anything still unresolved
    for r in recs:
        if r.get("repository_id") is None and r.get("status") != "MISSING":
            try:
                h = resolve_html(r["slug"])
                r.update({k: v for k, v in h.items() if k != "slug"})
            except Exception as e:
                r["status"] = "FAILED"
                r["error"] = str(e)
            time.sleep(1.5)

    os.makedirs(os.path.dirname(OUT_RAW), exist_ok=True)
    json.dump(recs, open(OUT_RAW, "w", encoding="utf-8"), indent=2, sort_keys=True)

    # frozen A + prior identities
    frozen = json.load(open(FROZEN_A, encoding="utf-8"))
    a_ids = {r.get("repository_id") for r in frozen["proposed"] if r.get("repository_id")}
    prior_ids = {r.get("repository_id") for r in frozen["prior"] if r.get("repository_id")}
    prior_tokens = {r["proposed_slug"].lower() for r in frozen["prior"]}

    b_ids = [r.get("repository_id") for r in recs]
    vb = [i for i in b_ids if i is not None]
    dups = sorted({i for i, c in __import__("collections").Counter(vb).items() if c > 1})
    inter_a = sorted(set(vb) & a_ids)
    inter_p = sorted(set(vb) & prior_ids)
    token_guard = [r["slug"].lower() for r in recs if r["slug"].lower() in prior_tokens]
    redirects = [r for r in recs if r.get("redirect_or_alias_status") == "REDIRECT"]
    missing = [r for r in recs if r.get("repository_id") is None]

    ok = (len(vb) == 216 and len(set(vb)) == 216 and not dups and not inter_a
          and not inter_p and not token_guard)
    print("resolved:", len(vb), "unique:", len(set(vb)), "dups:", dups)
    print("intersect A:", inter_a, "intersect prior:", inter_p, "token guard:", token_guard)
    print("redirects:", len(redirects), "missing:", len(missing))
    print("status:", "PASS" if ok else "FAIL")


def build_doc():
    recs = json.load(open(OUT_RAW, encoding="utf-8"))
    frozen = json.load(open(FROZEN_A, encoding="utf-8"))
    a_ids = {r.get("repository_id") for r in frozen["proposed"] if r.get("repository_id")}
    prior_ids = {r.get("repository_id") for r in frozen["prior"] if r.get("repository_id")}
    prior_tokens = {r["proposed_slug"].lower() for r in frozen["prior"]}
    b_ids = [r.get("repository_id") for r in recs]
    vb = [i for i in b_ids if i is not None]
    dups = sorted({i for i, c in __import__("collections").Counter(vb).items() if c > 1})
    inter_a = sorted(set(vb) & a_ids)
    inter_p = sorted(set(vb) & prior_ids)
    guard = [r["slug"].lower() for r in recs if r["slug"].lower() in prior_tokens]
    redirects = [r for r in recs if r.get("redirect_or_alias_status") == "REDIRECT"]
    missing = [r for r in recs if r.get("repository_id") is None]

    L = []
    a = L.append
    a("# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — DATASET-B-SOURCE-UNIVERSE-AUDIT")
    a("")
    a("```text")
    a("status       : DATASET_B_UNIVERSE_AUDITED (metadata-only; protocol")
    a("               freeze pending review)")
    a("audit_date   : 2026-08-25")
    a("branch       : codex/evidence-gated-task-sufficiency-00")
    a("scope        : Dataset B exact source universe + identity constraints")
    a("no issue metadata read : YES (no issue enumeration / title / body / semantics)")
    a("```")
    a("")
    a("## Check results")
    a("")
    a("```text")
    a("proposed Dataset B slugs         = %d (24 x 9 domains)" % len(recs))
    a("resolved repository identities  = %d" % len(vb))
    a("unique repository IDs           = %d" % len(set(vb)))
    a("duplicate repository IDs        = %d" % len(dups))
    a("B IDs ∩ frozen Dataset A IDs    = %s" % ("EMPTY" if not inter_a else str(inter_a)))
    a("B IDs ∩ prior evidence IDs      = %s" % ("EMPTY" if not inter_p else str(inter_p)))
    a("unresolved-prior-token name guard hits = %d" % len(guard))
    a("redirected aliases              = %d" % len(redirects))
    a("unresolved                      = %d" % len(missing))
    a("```")
    a("")
    a("## Identity rule (locked)")
    a("")
    a("```text")
    a("Authoritative frozen source identity = github_repository_id.")
    a("canonical_full_name is frozen descriptive metadata; proposed slug is")
    a("the input alias at draft time.")
    a("A later rename that preserves repository_id does NOT alter the frozen")
    a("source identity.")
    a("If two proposed slugs resolve to the same repository_id:")
    a("  HOLD_DATASET_B_SOURCE_IDENTITY_COLLISION")
    a("If novelty by repository_id is non-empty (vs frozen Dataset A or prior):")
    a("  HOLD_DATASET_B_SOURCE_NOVELTY_FAILURE")
    a("```")
    a("")
    a("## Redirected aliases (%d)" % len(redirects))
    a("")
    a("| proposed slug | repository_id | canonical full name |")
    a("|---|---:|---|")
    for r in sorted(redirects, key=lambda x: (x["domain"], x["order"])):
        a("| `%s` | %s | `%s` |" % (r["slug"], r.get("repository_id"), r.get("canonical_full_name")))
    a("")
    a("## Proposed Dataset B universe (216; fixed within-domain order)")
    a("")
    a("| domain | order | proposed slug | repository_id | canonical full name | status |")
    a("|---|---|---|---:|---|---|")
    for r in sorted(recs, key=lambda x: (x["domain"], x["order"])):
        rid = r.get("repository_id")
        canon = r.get("canonical_full_name") or "-"
        status = "REDIRECTED_ALIAS" if r.get("redirect_or_alias_status") == "REDIRECT" else "CANONICAL_AT_FREEZE"
        if rid is None:
            status = r.get("status", "UNRESOLVED")
        a("| %s | %d | `%s` | %s | `%s` | %s |" % (r["domain"], r["order"], r["slug"], rid if rid else "-", canon, status))
    a("")
    a("## Record hashes")
    a("")
    a("```text")
    a("dataset-b/SOURCE-UNIVERSE-RAW.json : %s" % sha256(OUT_RAW))
    a("dataset-b/tools/audit_b_universe.py: %s" % sha256(os.path.join(ROOT, "dataset-b", "tools", "audit_b_universe.py")))
    a("```")
    a("")
    a("## Boundary")
    a("")
    a("```text")
    a("Dataset B issue enumeration       : NOT AUTHORIZED")
    a("Dataset B seed acquisition        : NOT AUTHORIZED")
    a("Dataset B semantic adjudication   : NOT AUTHORIZED")
    a("Model manifest / prompt registry  : NOT AUTHORIZED")
    a("Model runs                        : NOT AUTHORIZED")
    a("```")
    with open(OUT_DOC, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("wrote", OUT_DOC)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--doc":
        build_doc()
    else:
        main()
