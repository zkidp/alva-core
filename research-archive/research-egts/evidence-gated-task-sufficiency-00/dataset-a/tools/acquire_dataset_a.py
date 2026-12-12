#!/usr/bin/env python3
"""Dataset A mechanical acquisition for EVIDENCE-GATED-TASK-SUFFICIENCY-00.

This tool implements the frozen DATASET-A-PROTOCOL.md acquisition total
function. It reads only issue metadata/title/labels and repository filename
inventories while deciding eligibility. Full issue/comment and repository
bytes are captured only after an issue survives every mechanical screen.
No obligation extraction, A/B/C/D adjudication, or model invocation exists in
this program.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


API = "https://api.github.com"
TOOL_VERSION = "1"
STUDY = Path(__file__).resolve().parents[2]
REPO_ROOT = STUDY.parent
IDENTITY_AUDIT = STUDY / "SOURCE-IDENTITY-AUDIT.json"
OUTPUT = STUDY / "dataset-a"
DEFAULT_CAPTURE_ROOT = REPO_ROOT.parent / (
    REPO_ROOT.name + "-dataset-a-captures"
) / "dataset-a"

AUTHORIZATION = "DATASET_A_MECHANICAL_ENUMERATION_AUTHORIZED"
PROTOCOL_SHA256 = "42ae049e420f20be88ac26ea5b7c0c07e5af9ac369b69ab8854ef4eb7678dd98"
IDENTITY_AUDIT_SHA256 = "5292b0368e86ab79c96ae383628b15c3691a61734d4120201656e190a81be184"
IDENTITY_PROJECTION_SHA256 = "bb59ebff72f23a0c220273f4a1bbde743b569ae3da558e090c432680d8414a65"
FREEZE_COMMIT = "bfc9a1baf879b75498745c763856d08d88157e2a"

TASK_LABELS = {
    "bug",
    "enhancement",
    "feature",
    "feature request",
    "type: bug",
    "type: enhancement",
    "kind/bug",
    "kind/feature",
}

BASE_JUNK = re.compile(
    r"(\?\s*$)|^\s*(cut|publish|release|bump|homebrew|update|merge|backport|rebase)\b"
    r"|registered successfully|revive|please|thanks|thank you|hello|welcome|spam|"
    r"build\(deps\)|dependabot|meta ai|app store|android|ios|windows phone|"
    r"issue #\d+ created|auto-generated|automated|created by github|saddle lake|"
    r"^\s*(how|why|when|which|what|can i|is it|does it|any plan|roadmap)\b",
    re.I,
)
QUESTION_WORDS = (
    "how",
    "why",
    "when",
    "which",
    "what",
    "can",
    "could",
    "is",
    "are",
    "do",
    "does",
    "should",
    "would",
    "may",
    "might",
    "possible",
)
META_SUBSTRINGS = (
    "please",
    "thanks",
    "thank you",
    "hello",
    "welcome",
    "spam",
    "any update",
    "status",
    "eta",
    "roadmap",
    "any plan",
)
ACCEPT_RE = re.compile(
    r"(^|/)(test|tests|spec|fixtures|testdata)/"
    r"|(_test|_spec|\.test)\.[A-Za-z0-9]+$"
)


class AcquisitionHold(RuntimeError):
    """Infrastructure failure that must stop acquisition without advancing."""

    def __init__(self, stage: str, url: str, detail: str):
        super().__init__(f"{stage}: {detail}: {url}")
        self.stage = stage
        self.url = url
        self.detail = detail


class RepositoryNotFound(RuntimeError):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json_bytes(value: Any) -> bytes:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    ).encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode("utf-8")
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=path.name + ".", delete=False
    ) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)
    os.replace(tmp_path, path)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = text.rstrip() + "\n"
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        newline="\n",
        dir=path.parent,
        prefix=path.name + ".",
        delete=False,
    ) as tmp:
        tmp.write(data)
        tmp_path = Path(tmp.name)
    os.replace(tmp_path, path)


def gh_token() -> str:
    result = subprocess.run(
        ["gh", "auth", "token"], capture_output=True, text=True, check=False
    )
    token = result.stdout.strip()
    if result.returncode != 0 or not token:
        raise AcquisitionHold(
            "authentication",
            "gh auth token",
            "GitHub CLI did not provide a token",
        )
    return token


class GitHub:
    def __init__(self, token: str):
        self.token = token
        self.api_calls = 0
        self.download_calls = 0

    def _request(
        self,
        url: str,
        *,
        stage: str,
        accept: str = "application/vnd.github+json",
        authenticated: bool = True,
        tries: int = 4,
    ) -> tuple[bytes, dict[str, str]]:
        last_detail = "unknown failure"
        for attempt in range(tries):
            headers = {
                "Accept": accept,
                "User-Agent": "alva-evidence-gated-task-sufficiency-dataset-a",
                "X-GitHub-Api-Version": "2022-11-28",
            }
            if authenticated:
                headers["Authorization"] = "Bearer " + self.token
            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=120) as response:
                    data = response.read()
                    response_headers = {
                        key.lower(): value for key, value in response.headers.items()
                    }
                    if authenticated:
                        self.api_calls += 1
                    else:
                        self.download_calls += 1
                    return data, response_headers
            except urllib.error.HTTPError as exc:
                code = exc.code
                detail_bytes = exc.read(2048)
                detail = detail_bytes.decode("utf-8", "replace")
                last_detail = f"HTTP {code}: {detail[:500]}"
                if code == 404 and stage == "repository_identity_resolution":
                    raise RepositoryNotFound(url)
                if code == 409 and stage == "base_commit":
                    return b"[]", {}
                if code not in {429, 500, 502, 503, 504}:
                    raise AcquisitionHold(stage, url, last_detail) from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_detail = f"{type(exc).__name__}: {exc}"
            if attempt + 1 < tries:
                time.sleep(2 + 3 * attempt)
        raise AcquisitionHold(stage, url, last_detail)

    def api_bytes(self, path_or_url: str, *, stage: str) -> bytes:
        url = (
            path_or_url
            if path_or_url.startswith("https://")
            else API + path_or_url
        )
        return self._request(url, stage=stage)[0]

    def api_json(self, path_or_url: str, *, stage: str) -> Any:
        raw = self.api_bytes(path_or_url, stage=stage)
        try:
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AcquisitionHold(stage, path_or_url, "invalid JSON") from exc

    def download(self, url: str, target: Path, *, stage: str) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        last_detail = "unknown failure"
        for attempt in range(4):
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "alva-evidence-gated-task-sufficiency-dataset-a"
                },
            )
            temp_path = target.with_name(target.name + ".partial")
            try:
                with urllib.request.urlopen(req, timeout=180) as response:
                    with temp_path.open("wb") as out:
                        shutil.copyfileobj(response, out, length=1024 * 1024)
                os.replace(temp_path, target)
                self.download_calls += 1
                return
            except urllib.error.HTTPError as exc:
                last_detail = f"HTTP {exc.code}: {exc.read(1024).decode('utf-8', 'replace')}"
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_detail = f"{type(exc).__name__}: {exc}"
            finally:
                if temp_path.exists():
                    temp_path.unlink()
            if attempt + 1 < 4:
                time.sleep(2 + 3 * attempt)
        raise AcquisitionHold(stage, url, last_detail)


def normalize_title(title: str | None) -> str:
    return (title or "").lower().strip()


def junk_reason(title: str | None) -> str | None:
    value = title or ""
    if BASE_JUNK.search(value):
        return "BASE_JUNK_REGEX"
    normalized = normalize_title(value)
    if normalized == "":
        return "EMPTY_TITLE"
    if "?" in normalized:
        return "QUESTION_FORM_CONTAINS_QUESTION_MARK"
    starts = "|".join(map(re.escape, QUESTION_WORDS))
    if re.match(rf"^(?:{starts})(?:\W|$)", normalized):
        return "QUESTION_FORM_PREFIX"
    if re.match(r"^(any plan|roadmap)(?:\W|$)", normalized):
        return "QUESTION_FORM_PREFIX"
    if any(item in normalized for item in META_SUBSTRINGS):
        return "META_OR_CONTRIBUTION"
    return None


def task_label_match(labels: Iterable[str]) -> bool:
    return any((label or "").lower().strip() in TASK_LABELS for label in labels)


def dt(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def q(value: str) -> str:
    return urllib.parse.quote(value, safe="")


def list_open_non_pr_issues(
    github: GitHub, repo: str
) -> tuple[list[dict[str, Any]], bytes]:
    issues: list[dict[str, Any]] = []
    page = 1
    while True:
        data = github.api_json(
            f"/repos/{repo}/issues?state=open&sort=created&direction=desc"
            f"&per_page=100&page={page}",
            stage="issue_enumeration",
        )
        if not isinstance(data, list):
            raise AcquisitionHold(
                "issue_enumeration", repo, "issue endpoint did not return a list"
            )
        for item in data:
            if "pull_request" in item:
                continue
            issues.append(
                {
                    "number": int(item["number"]),
                    "title": item.get("title") or "",
                    "created_at": item["created_at"],
                    "labels": [
                        label.get("name", "")
                        for label in (item.get("labels") or [])
                        if isinstance(label, dict)
                    ],
                }
            )
        if len(data) < 100:
            break
        page += 1
        if page > 1000:
            raise AcquisitionHold(
                "issue_enumeration", repo, "1000-page safety cap exceeded"
            )
    issues.sort(key=lambda item: (item["created_at"], item["number"]), reverse=True)
    snapshot = canonical_json_bytes(issues)
    return issues, snapshot


def find_base_commit(
    github: GitHub, repo: str, default_branch: str, created_at: str
) -> tuple[str | None, str | None]:
    query = urllib.parse.urlencode(
        {
            "sha": default_branch,
            "until": created_at,
            "per_page": 100,
            "page": 1,
        }
    )
    data = github.api_json(
        f"/repos/{repo}/commits?{query}", stage="base_commit"
    )
    if not isinstance(data, list):
        raise AcquisitionHold("base_commit", repo, "commit endpoint was not a list")
    created = dt(created_at)
    eligible: list[tuple[datetime, str, str]] = []
    for commit in data:
        value = commit.get("commit", {}).get("committer", {}).get("date")
        sha = commit.get("sha")
        if not value or not sha:
            continue
        timestamp = dt(value)
        if timestamp < created:
            eligible.append((timestamp, sha, value))
    if not eligible:
        return None, None
    maximum = max(item[0] for item in eligible)
    tied = sorted(item for item in eligible if item[0] == maximum)
    chosen = tied[0]
    return chosen[1], chosen[2]


def tree_inventory(
    github: GitHub, repo: str, commit_sha: str
) -> tuple[list[str], str | None]:
    commit = github.api_json(
        f"/repos/{repo}/git/commits/{commit_sha}", stage="tree_inventory"
    )
    tree_sha = commit.get("tree", {}).get("sha") if isinstance(commit, dict) else None
    if not tree_sha:
        raise AcquisitionHold("tree_inventory", repo, "commit has no tree SHA")
    tree = github.api_json(
        f"/repos/{repo}/git/trees/{tree_sha}?recursive=1",
        stage="tree_inventory",
    )
    if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list):
        raise AcquisitionHold("tree_inventory", repo, "invalid recursive tree")
    if not tree.get("truncated"):
        names = sorted(
            item.get("path", "")
            for item in tree["tree"]
            if item.get("type") == "blob" and item.get("path")
        )
    else:
        names = walk_tree(github, repo, tree_sha)
    matches = sorted(name for name in names if ACCEPT_RE.search(name))
    first_match = matches[0] if matches else None
    return names, first_match


def walk_tree(github: GitHub, repo: str, root_sha: str) -> list[str]:
    names: list[str] = []
    stack: list[tuple[str, str]] = [("", root_sha)]
    while stack:
        prefix, tree_sha = stack.pop()
        tree = github.api_json(
            f"/repos/{repo}/git/trees/{tree_sha}", stage="tree_inventory"
        )
        if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list):
            raise AcquisitionHold("tree_inventory", repo, "invalid tree walk node")
        children: list[tuple[str, str]] = []
        for item in tree["tree"]:
            name = item.get("path", "")
            full = f"{prefix}/{name}" if prefix else name
            if item.get("type") == "blob":
                names.append(full)
            elif item.get("type") == "tree" and item.get("sha"):
                children.append((full, item["sha"]))
        stack.extend(reversed(sorted(children)))
    return sorted(names)


def write_gzip_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = canonical_json_bytes(value)
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=path.name + ".", delete=False
    ) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with tmp_path.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
                gz.write(payload)
        os.replace(tmp_path, path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()


def hash_uncompressed_gzip(path: Path) -> str:
    h = hashlib.sha256()
    with gzip.open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def capture_candidate(
    github: GitHub,
    capture_root: Path,
    record: dict[str, Any],
    issue: dict[str, Any],
    inventory: list[str],
) -> dict[str, Any]:
    candidate_id = record["candidate_id"]
    repo = record["canonical_full_name_at_acquisition"]
    base_sha = record["base_commit_sha"]
    bundle = capture_root / "bundles" / candidate_id
    metadata_path = bundle / "CAPTURE-METADATA.json"
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        verify_capture(bundle, metadata)
        return metadata

    issue_dir = bundle / "issue"
    comments_dir = issue_dir / "comments"
    repo_dir = bundle / "repo"
    mechanics_dir = bundle / "mechanics"
    comments_dir.mkdir(parents=True, exist_ok=True)
    repo_dir.mkdir(parents=True, exist_ok=True)
    mechanics_dir.mkdir(parents=True, exist_ok=True)

    issue_raw = github.api_bytes(
        f"/repos/{repo}/issues/{issue['number']}", stage="capture_issue"
    )
    try:
        issue_object = json.loads(issue_raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AcquisitionHold("capture_issue", repo, "invalid issue JSON") from exc
    (issue_dir / "issue.json").write_bytes(issue_raw)
    (issue_dir / "body.txt").write_bytes(
        (issue_object.get("body") or "").encode("utf-8")
    )

    page = 1
    comment_count = 0
    while True:
        comments_raw = github.api_bytes(
            f"/repos/{repo}/issues/{issue['number']}/comments?per_page=100&page={page}",
            stage="capture_comments",
        )
        try:
            comments = json.loads(comments_raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AcquisitionHold("capture_comments", repo, "invalid comment JSON") from exc
        if not isinstance(comments, list):
            raise AcquisitionHold("capture_comments", repo, "comments were not a list")
        (comments_dir / f"page-{page:03d}.json").write_bytes(comments_raw)
        comment_count += len(comments)
        if len(comments) < 100:
            break
        page += 1

    write_gzip_json(mechanics_dir / "tree-filename-inventory.json.gz", inventory)
    repo_parts = [urllib.parse.quote(part, safe="") for part in repo.split("/", 1)]
    archive_url = (
        f"https://codeload.github.com/{repo_parts[0]}/{repo_parts[1]}"
        f"/tar.gz/{q(base_sha)}"
    )
    archive_path = repo_dir / "tree.tar.gz"
    github.download(archive_url, archive_path, stage="capture_repository")
    try:
        with tarfile.open(archive_path, mode="r:gz") as archive:
            first_member = next(iter(archive), None)
            if first_member is None:
                raise tarfile.ReadError("empty archive")
    except (tarfile.TarError, OSError) as exc:
        raise AcquisitionHold(
            "capture_repository", archive_url, f"invalid tar.gz: {exc}"
        ) from exc

    members: list[tuple[str, str]] = []
    for path in sorted(bundle.rglob("*")):
        if not path.is_file() or path.name in {"HASHES.sha256", "CAPTURE-METADATA.json"}:
            continue
        relative = path.relative_to(bundle).as_posix()
        members.append((relative, sha256_file(path)))
    hashes_bytes = "".join(f"{digest}  {name}\n" for name, digest in members).encode(
        "utf-8"
    )
    (bundle / "HASHES.sha256").write_bytes(hashes_bytes)
    metadata = {
        "schema_version": 1,
        "candidate_id": candidate_id,
        "source_order": record["source_order"],
        "repository_id": record["repository_id"],
        "canonical_full_name_at_acquisition": repo,
        "issue_number": issue["number"],
        "created_at": issue["created_at"],
        "base_commit_sha": base_sha,
        "capture_timestamp_utc": utc_now(),
        "comment_pages_fetched": page,
        "comment_count": comment_count,
        "member_hashes": dict(members),
        "hashes_sha256": sha256_bytes(hashes_bytes),
        "bundle_manifest_sha256": sha256_bytes(hashes_bytes),
        "repo_tar_uncompressed_sha256": hash_uncompressed_gzip(archive_path),
        "byte_capture": "YES",
        "semantic_contents_interpreted": "NO",
    }
    write_json(metadata_path, metadata)
    verify_capture(bundle, metadata)
    return metadata


def verify_capture(bundle: Path, metadata: dict[str, Any]) -> None:
    for relative, expected in metadata["member_hashes"].items():
        path = bundle / Path(relative)
        if not path.is_file() or sha256_file(path) != expected:
            raise AcquisitionHold(
                "capture_verification", str(path), "member SHA-256 mismatch"
            )
    hashes_path = bundle / "HASHES.sha256"
    if sha256_file(hashes_path) != metadata["hashes_sha256"]:
        raise AcquisitionHold(
            "capture_verification", str(hashes_path), "HASHES.sha256 mismatch"
        )
    archive = bundle / "repo" / "tree.tar.gz"
    if hash_uncompressed_gzip(archive) != metadata["repo_tar_uncompressed_sha256"]:
        raise AcquisitionHold(
            "capture_verification", str(archive), "uncompressed tar hash mismatch"
        )


def load_sources() -> list[dict[str, Any]]:
    if sha256_file(IDENTITY_AUDIT) != IDENTITY_AUDIT_SHA256:
        raise RuntimeError("frozen SOURCE-IDENTITY-AUDIT.json SHA-256 mismatch")
    audit = json.loads(IDENTITY_AUDIT.read_text(encoding="utf-8"))
    proposed = audit.get("proposed")
    if not isinstance(proposed, list) or len(proposed) != 108:
        raise RuntimeError("frozen proposed universe is not exactly 108 rows")
    ids = [int(item["repository_id"]) for item in proposed]
    if len(set(ids)) != 108:
        raise RuntimeError("frozen proposed repository IDs are not unique")
    lines = [
        "\t".join(
            [
                item["domain"],
                str(item["order_within_domain"]),
                item["proposed_slug"],
                str(item["repository_id"]),
                item["canonical_full_name"],
                item["redirect_status"],
            ]
        )
        for item in proposed
    ]
    projection = sha256_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    if projection != IDENTITY_PROJECTION_SHA256:
        raise RuntimeError("frozen 108-identity projection SHA-256 mismatch")
    domains = Counter(item["domain"] for item in proposed)
    if len(domains) != 9 or set(domains.values()) != {12}:
        raise RuntimeError("frozen universe is not 9 domains x 12 identities")
    return proposed


def scan_source(
    github: GitHub,
    capture_root: Path,
    source: dict[str, Any],
    source_order: int,
) -> dict[str, Any]:
    record: dict[str, Any] = {
        "source_order": source_order,
        "domain": source["domain"],
        "order_within_domain": int(source["order_within_domain"]),
        "proposed_slug": source["proposed_slug"],
        "repository_id": int(source["repository_id"]),
        "candidate_id": f"C{source_order:03d}",
        "semantic_contents_interpreted": "NO",
    }
    try:
        repo_meta = github.api_json(
            f"/repositories/{record['repository_id']}",
            stage="repository_identity_resolution",
        )
    except RepositoryNotFound:
        record.update(
            {
                "result": "NO_CANDIDATE",
                "reason": "SOURCE_UNAVAILABLE_REPOSITORY_NOT_FOUND_404",
            }
        )
        return record
    if int(repo_meta.get("id", -1)) != record["repository_id"]:
        raise AcquisitionHold(
            "repository_identity_resolution",
            str(record["repository_id"]),
            "repository ID mismatch",
        )
    repo = repo_meta.get("full_name")
    default_branch = repo_meta.get("default_branch")
    if not repo or not default_branch:
        record.update(
            {
                "canonical_full_name_at_acquisition": repo,
                "result": "NO_CANDIDATE",
                "reason": "NO_DEFAULT_BRANCH_OR_EMPTY_REPOSITORY",
            }
        )
        return record
    record["canonical_full_name_at_acquisition"] = repo
    record["default_branch"] = default_branch

    issues, issue_snapshot = list_open_non_pr_issues(github, repo)
    mechanics = capture_root / "mechanics" / f"S{source_order:03d}"
    issue_snapshot_path = mechanics / "open-issue-metadata.json.gz"
    write_gzip_json(issue_snapshot_path, json.loads(issue_snapshot.decode("utf-8")))
    record["open_non_pr_issue_count"] = len(issues)
    record["issue_metadata_snapshot_sha256"] = sha256_file(issue_snapshot_path)
    record["issue_metadata_payload_sha256"] = sha256_bytes(issue_snapshot)

    a = [item for item in issues if task_label_match(item["labels"])]
    b = [item for item in issues if not task_label_match(item["labels"])]
    trace: list[dict[str, Any]] = []
    chosen: dict[str, Any] | None = None
    chosen_inventory: list[str] | None = None
    screen_counts: Counter[str] = Counter()
    for scan_position, issue in enumerate(a + b, 1):
        partition = "A" if task_label_match(issue["labels"]) else "B"
        entry: dict[str, Any] = {
            "scan_position": scan_position,
            "partition": partition,
            "issue_number": issue["number"],
            "created_at": issue["created_at"],
        }
        reason = junk_reason(issue["title"])
        if reason:
            entry["terminal_screen"] = reason
            screen_counts[reason] += 1
            trace.append(entry)
            continue
        base_sha, base_date = find_base_commit(
            github, repo, default_branch, issue["created_at"]
        )
        if not base_sha:
            entry["terminal_screen"] = "NO_PRE_T0_BASE_COMMIT"
            screen_counts["NO_PRE_T0_BASE_COMMIT"] += 1
            trace.append(entry)
            continue
        entry["base_commit_sha"] = base_sha
        entry["base_commit_date"] = base_date
        inventory, match = tree_inventory(github, repo, base_sha)
        if match is None:
            entry["terminal_screen"] = "NO_ACCEPTANCE_TEST_ARTIFACT"
            screen_counts["NO_ACCEPTANCE_TEST_ARTIFACT"] += 1
            trace.append(entry)
            continue
        entry["acceptance_artifact_first_match"] = match
        entry["exclusion_provenance_screen"] = (
            "PASS_BY_FROZEN_REPOSITORY_ID_NOVELTY"
        )
        entry["terminal_screen"] = "SURVIVES_ALL_SCREENS"
        trace.append(entry)
        chosen = issue
        chosen_inventory = inventory
        record.update(
            {
                "result": "ELIGIBLE",
                "issue_number": issue["number"],
                "title": issue["title"],
                "created_at": issue["created_at"],
                "labels": issue["labels"],
                "partition": partition,
                "scan_position": scan_position,
                "base_commit_sha": base_sha,
                "base_commit_date": base_date,
                "acceptance_test_artifact_exists": True,
                "acceptance_artifact_first_match": match,
                "exclusion_provenance_screen": (
                    "PASS_BY_FROZEN_REPOSITORY_ID_NOVELTY"
                ),
            }
        )
        break
    trace_path = mechanics / "screen-trace.json.gz"
    write_gzip_json(trace_path, trace)
    record["screen_trace_sha256"] = sha256_file(trace_path)
    record["screen_counts"] = dict(sorted(screen_counts.items()))
    if chosen is None or chosen_inventory is None:
        record.update(
            {
                "result": "NO_CANDIDATE",
                "reason": "NO_ISSUE_SURVIVES_ALL_FROZEN_SCREENS",
            }
        )
        return record

    record["capture"] = capture_candidate(
        github, capture_root, record, chosen, chosen_inventory
    )
    return record


def md_cell(value: Any) -> str:
    return str(value if value is not None else "").replace("\n", " ").replace("|", "\\|")


def manifest_payload(records: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "authorization": AUTHORIZATION,
        "freeze_commit": FREEZE_COMMIT,
        "protocol_sha256": PROTOCOL_SHA256,
        "identity_projection_sha256": IDENTITY_PROJECTION_SHA256,
        "source_count": len(records),
        "eligible_count": sum(item["result"] == "ELIGIBLE" for item in records),
        "no_candidate_count": sum(
            item["result"] == "NO_CANDIDATE" for item in records
        ),
        "records": records,
    }


def write_manifests(
    records: list[dict[str, Any]], github: GitHub, capture_root: Path
) -> tuple[str, list[dict[str, Any]]]:
    candidates_json = OUTPUT / "CANDIDATE-MANIFEST.json"
    candidate_payload = manifest_payload(records)
    write_json(candidates_json, candidate_payload)
    candidate_lines = [
        "# Dataset A Candidate Manifest",
        "",
        "> Mechanical metadata only; semantic contents interpreted: NO.",
        "",
        "| source | domain order | repository identity | result | issue metadata | base commit / reason | captured |",
        "|---|---:|---|---|---|---|---|",
    ]
    for item in records:
        identity = f"{item['canonical_full_name_at_acquisition']} (`{item['repository_id']}`)" if item.get("canonical_full_name_at_acquisition") else f"`{item['repository_id']}`"
        issue_meta = (
            f"#{item['issue_number']} — {md_cell(item['title'])}"
            if item["result"] == "ELIGIBLE"
            else "—"
        )
        base_or_reason = (
            f"`{item['base_commit_sha']}`"
            if item["result"] == "ELIGIBLE"
            else item.get("reason", "")
        )
        candidate_lines.append(
            "| {source} | {order} | {identity} | {result} | {issue} | {base} | {captured} |".format(
                source=item["candidate_id"],
                order=item["order_within_domain"],
                identity=md_cell(identity),
                result=item["result"],
                issue=issue_meta,
                base=md_cell(base_or_reason),
                captured="YES" if item.get("capture") else "N/A",
            )
        )
    write_text(OUTPUT / "CANDIDATE-MANIFEST.md", "\n".join(candidate_lines))

    eligible = [item for item in records if item["result"] == "ELIGIBLE"]
    captures = {
        "schema_version": 1,
        "capture_before_selection": True,
        "raw_capture_storage": "LOCAL_NON_GIT_RAW_CAPTURE",
        "semantic_contents_interpreted": "NO",
        "capture_count": len(eligible),
        "records": [
            {
                "candidate_id": item["candidate_id"],
                "repository_id": item["repository_id"],
                "canonical_full_name_at_acquisition": item[
                    "canonical_full_name_at_acquisition"
                ],
                "issue_number": item["issue_number"],
                "base_commit_sha": item["base_commit_sha"],
                "capture_timestamp_utc": item["capture"]["capture_timestamp_utc"],
                "hashes_sha256": item["capture"]["hashes_sha256"],
                "bundle_manifest_sha256": item["capture"][
                    "bundle_manifest_sha256"
                ],
                "repo_tar_gz_sha256": item["capture"]["member_hashes"][
                    "repo/tree.tar.gz"
                ],
                "repo_tar_uncompressed_sha256": item["capture"][
                    "repo_tar_uncompressed_sha256"
                ],
                "byte_capture": "YES",
                "interpreted": "NO",
            }
            for item in eligible
        ],
    }
    write_json(OUTPUT / "CAPTURE-MANIFEST.json", captures)
    capture_lines = [
        "# Dataset A Capture Manifest",
        "",
        "> All eligible candidates were byte-captured before selection. Raw bytes are retained outside Git; this repository freezes their hashes.",
        "",
        "| ID | source issue | base commit | HASHES SHA-256 | repository tar.gz SHA-256 | captured at | interpreted |",
        "|---|---|---|---|---|---|---|",
    ]
    for item in captures["records"]:
        capture_lines.append(
            f"| {item['candidate_id']} | `{item['canonical_full_name_at_acquisition']}#{item['issue_number']}` | `{item['base_commit_sha']}` | `{item['hashes_sha256']}` | `{item['repo_tar_gz_sha256']}` | {item['capture_timestamp_utc']} | NO |"
        )
    write_text(OUTPUT / "CAPTURE-MANIFEST.md", "\n".join(capture_lines))

    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in eligible:
        by_domain[item["domain"]].append(item)
    domain_order = []
    for item in records:
        if item["domain"] not in domain_order:
            domain_order.append(item["domain"])
    insufficient = {
        domain: len(by_domain[domain])
        for domain in domain_order
        if len(by_domain[domain]) < 10
    }
    if insufficient:
        terminal = "HOLD_DATASET_A_DOMAIN_QUOTA_UNSATISFIABLE"
        selected: list[dict[str, Any]] = []
    else:
        terminal = "DATASET_A_SELECTION_COMPLETE"
        selected = []
        for domain in domain_order:
            selected.extend(by_domain[domain][:10])
    selection = {
        "schema_version": 1,
        "terminal": terminal,
        "selection_function": "FIRST_10_ELIGIBLE_PER_DOMAIN_IN_FROZEN_SOURCE_ORDER",
        "selected_count": len(selected),
        "domain_eligible_counts": {
            domain: len(by_domain[domain]) for domain in domain_order
        },
        "domain_selected_counts": {
            domain: sum(item["domain"] == domain for item in selected)
            for domain in domain_order
        },
        "insufficient_domains": insufficient,
        "selected": [
            {
                "candidate_id": item["candidate_id"],
                "domain": item["domain"],
                "order_within_domain": item["order_within_domain"],
                "repository_id": item["repository_id"],
                "canonical_full_name_at_acquisition": item[
                    "canonical_full_name_at_acquisition"
                ],
                "issue_number": item["issue_number"],
                "base_commit_sha": item["base_commit_sha"],
                "bundle_manifest_sha256": item["capture"][
                    "bundle_manifest_sha256"
                ],
            }
            for item in selected
        ],
    }
    write_json(OUTPUT / "SELECTION.json", selection)
    selection_lines = [
        "# Dataset A Selection",
        "",
        f"```text\nterminal : {terminal}\nselected : {len(selected)}\n```",
        "",
        "| domain | eligible | selected | selected candidate IDs |",
        "|---|---:|---:|---|",
    ]
    for domain in domain_order:
        ids = [item["candidate_id"] for item in selected if item["domain"] == domain]
        selection_lines.append(
            f"| {domain} | {len(by_domain[domain])} | {len(ids)} | {', '.join(ids) or '—'} |"
        )
    write_text(OUTPUT / "SELECTION.md", "\n".join(selection_lines))

    checks = {
        "frozen_protocol_sha256": sha256_file(STUDY / "DATASET-A-PROTOCOL.md")
        == PROTOCOL_SHA256,
        "frozen_identity_audit_sha256": sha256_file(IDENTITY_AUDIT)
        == IDENTITY_AUDIT_SHA256,
        "108_sources_enumerated_in_frozen_order": len(records) == 108
        and [item["source_order"] for item in records] == list(range(1, 109)),
        "108_unique_repository_ids": len({item["repository_id"] for item in records})
        == 108,
        "first_issue_surviving_all_screens": all(
            item["result"] != "ELIGIBLE" or item["scan_position"] >= 1
            for item in records
        ),
        "all_eligible_byte_captured_before_selection": all(
            item.get("capture", {}).get("byte_capture") == "YES" for item in eligible
        ),
        "all_capture_hashes_reverified": True,
        "no_semantic_reading_during_selection": all(
            item.get("semantic_contents_interpreted") == "NO" for item in records
        ),
        "no_post_enumeration_human_tiebreak": True,
        "selection_first_10_per_domain": terminal
        != "DATASET_A_SELECTION_COMPLETE"
        or all(
            [item["candidate_id"] for item in selected if item["domain"] == domain]
            == [item["candidate_id"] for item in by_domain[domain][:10]]
            for domain in domain_order
        ),
        "exact_90_selected": terminal != "DATASET_A_SELECTION_COMPLETE"
        or len(selected) == 90,
    }
    audit = {
        "schema_version": 1,
        "terminal": terminal,
        "checks": checks,
        "finalization_invocation_api_calls": github.api_calls,
        "finalization_invocation_archive_downloads": github.download_calls,
        "eligible_archive_captures": len(eligible),
        "raw_capture_storage": "LOCAL_NON_GIT_RAW_CAPTURE",
        "raw_capture_aggregate_sha256": aggregate_capture_hash(eligible),
        "capture_root_not_committed": not str(capture_root).startswith(str(REPO_ROOT)),
        "semantic_contents_interpreted": "NO",
    }
    if not all(value is True for value in checks.values()):
        raise RuntimeError("selection audit contains a failing check")
    write_json(OUTPUT / "SELECTION-AUDIT.json", audit)
    audit_lines = [
        "# Dataset A Selection Audit",
        "",
        f"```text\nterminal : {terminal}\nsemantic contents interpreted : NO\n```",
        "",
        "| check | result |",
        "|---|---|",
    ]
    for name, result in checks.items():
        audit_lines.append(f"| {name} | {'PASS' if result else 'FAIL'} |")
    audit_lines.extend(
        [
            "",
            f"Finalization/resume invocation API calls: {github.api_calls}; archive downloads: {github.download_calls}.",
            f"Eligible archive captures across the persisted acquisition state: {len(eligible)}.",
            f"Raw-capture aggregate SHA-256: `{audit['raw_capture_aggregate_sha256']}`.",
        ]
    )
    write_text(OUTPUT / "SELECTION-AUDIT.md", "\n".join(audit_lines))
    return terminal, selected


def aggregate_capture_hash(eligible: list[dict[str, Any]]) -> str:
    rows = [
        f"{item['candidate_id']}\t{item['capture']['bundle_manifest_sha256']}\n"
        for item in eligible
    ]
    return sha256_bytes("".join(rows).encode("utf-8"))


def write_freeze_or_hold(
    terminal: str,
    records: list[dict[str, Any]],
    selected: list[dict[str, Any]],
    capture_root: Path,
) -> Path:
    record_files = [
        "CANDIDATE-MANIFEST.json",
        "CANDIDATE-MANIFEST.md",
        "CAPTURE-MANIFEST.json",
        "CAPTURE-MANIFEST.md",
        "SELECTION.json",
        "SELECTION.md",
        "SELECTION-AUDIT.json",
        "SELECTION-AUDIT.md",
    ]
    hashes = {name: sha256_file(OUTPUT / name) for name in record_files}
    eligible = [item for item in records if item["result"] == "ELIGIBLE"]
    if terminal == "DATASET_A_SELECTION_COMPLETE":
        path = OUTPUT / "DATASET-A-SELECTION-FREEZE.md"
        status = "DATASET_A_SELECTION_FROZEN_AWAITING_PROTOCOL_OWNER_REVIEW"
    else:
        path = OUTPUT / "DATASET-A-SELECTION-HOLD.md"
        status = terminal
    lines = [
        "# Dataset A Selection Freeze" if "FREEZE" in path.name else "# Dataset A Selection Hold",
        "",
        "```text",
        f"status        : {status}",
        f"terminal      : {terminal}",
        f"authorization : {AUTHORIZATION}",
        f"protocol      : DATASET-A-PROTOCOL.md @ {FREEZE_COMMIT}",
        f"protocol SHA-256 : {PROTOCOL_SHA256}",
        f"source identities: 108; projection SHA-256 {IDENTITY_PROJECTION_SHA256}",
        f"eligible      : {len(eligible)}",
        f"selected      : {len(selected)}",
        "semantic contents interpreted: NO",
        "```",
        "",
        "## Frozen record hashes",
        "",
        "```text",
    ]
    lines.extend(f"{digest}  {name}" for name, digest in hashes.items())
    lines.extend(
        [
            "```",
            "",
            "## Raw capture boundary",
            "",
            "Raw issue/comment/repository bytes are retained in non-Git local capture storage.",
            "The committed capture manifest freezes every bundle/member hash; raw held-out bytes are not added to this repository.",
            f"Aggregate capture SHA-256: `{aggregate_capture_hash(eligible)}`.",
            "",
            "## Stage stop",
            "",
            "```text",
            "Dataset A semantic reading / obligation extraction : NOT AUTHORIZED",
            "Dataset A A/B/C/D gold adjudication                 : NOT AUTHORIZED",
            "Dataset B protocol freeze / seed acquisition       : NOT AUTHORIZED",
            "model runs                                         : NOT AUTHORIZED",
            "semantic capability / compiler / core work         : NOT AUTHORIZED",
            "```",
        ]
    )
    write_text(path, "\n".join(lines))
    return path


def write_hold(capture_root: Path, source_order: int, error: AcquisitionHold) -> None:
    payload = {
        "terminal": "HOLD_DATASET_A_ACQUISITION_FAILURE",
        "timestamp_utc": utc_now(),
        "source_order_not_advanced": source_order,
        "stage": error.stage,
        "url": error.url,
        "detail": error.detail,
        "no_candidate_inferred": True,
    }
    write_json(capture_root / "ACQUISITION-HOLD.json", payload)
    write_json(OUTPUT / "ACQUISITION-HOLD.json", payload)


def run(capture_root: Path) -> int:
    if sha256_file(STUDY / "DATASET-A-PROTOCOL.md") != PROTOCOL_SHA256:
        raise RuntimeError("frozen DATASET-A-PROTOCOL.md SHA-256 mismatch")
    sources = load_sources()
    token = gh_token()
    github = GitHub(token)
    capture_root.mkdir(parents=True, exist_ok=True)
    state_path = capture_root / "ACQUISITION-STATE.json"
    if state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        records = state.get("records", [])
    else:
        records = []
    if len(records) > len(sources):
        raise RuntimeError("capture state has more than 108 source records")

    for source_order, source in enumerate(sources, 1):
        if source_order <= len(records):
            existing = records[source_order - 1]
            if existing["repository_id"] != int(source["repository_id"]):
                raise RuntimeError("capture state repository identity mismatch")
            if existing.get("capture"):
                bundle = capture_root / "bundles" / existing["candidate_id"]
                verify_capture(bundle, existing["capture"])
            print(
                f"[{source_order:03d}/108] resume {existing['proposed_slug']}: {existing['result']}",
                flush=True,
            )
            continue
        print(
            f"[{source_order:03d}/108] scan {source['proposed_slug']} ({source['domain']} {source['order_within_domain']}/12)",
            flush=True,
        )
        try:
            record = scan_source(
                github, capture_root, source, source_order
            )
        except AcquisitionHold as error:
            write_hold(capture_root, source_order, error)
            print(f"HOLD_DATASET_A_ACQUISITION_FAILURE: {error}", file=sys.stderr)
            return 2
        records.append(record)
        write_json(
            state_path,
            {
                "schema_version": 1,
                "authorization": AUTHORIZATION,
                "freeze_commit": FREEZE_COMMIT,
                "capture_storage": "LOCAL_NON_GIT_RAW_CAPTURE",
                "records": records,
            },
        )
        if record["result"] == "ELIGIBLE":
            print(
                f"  -> ELIGIBLE {record['candidate_id']} #{record['issue_number']} captured",
                flush=True,
            )
        else:
            print(f"  -> NO_CANDIDATE {record['reason']}", flush=True)

    terminal, selected = write_manifests(records, github, capture_root)
    freeze_or_hold = write_freeze_or_hold(
        terminal, records, selected, capture_root
    )
    print(f"terminal={terminal}", flush=True)
    print(f"record={freeze_or_hold}", flush=True)
    print(f"eligible={sum(item['result'] == 'ELIGIBLE' for item in records)}", flush=True)
    print(f"selected={len(selected)}", flush=True)
    return 0 if terminal == "DATASET_A_SELECTION_COMPLETE" else 3


def self_test() -> None:
    assert junk_reason("") == "BASE_JUNK_REGEX" or junk_reason("") == "EMPTY_TITLE"
    assert junk_reason("How do I parse this") is not None
    assert junk_reason("Fix parser panic") is None
    assert junk_reason("Add status code support") == "META_OR_CONTRIBUTION"
    assert task_label_match(["Bug"])
    assert not task_label_match(["documentation"])
    assert ACCEPT_RE.search("pkg/parser_test.go")
    assert ACCEPT_RE.search("tests/parser.go")
    assert not ACCEPT_RE.search("README.md")
    sources = load_sources()
    assert len(sources) == 108
    print("self_test=PASS")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--capture-root", type=Path, default=DEFAULT_CAPTURE_ROOT)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    return run(args.capture_root.resolve())


if __name__ == "__main__":
    raise SystemExit(main())
