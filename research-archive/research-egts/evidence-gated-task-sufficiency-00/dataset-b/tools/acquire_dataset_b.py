#!/usr/bin/env python3
"""Dataset B mechanical acquisition for EVIDENCE-GATED-TASK-SUFFICIENCY-00.

Implements the frozen DATASET-B-PROTOCOL.md acquisition total function,
which INHERITS Dataset A's corrected "FIRST issue surviving ALL screens"
semantics. Reads only issue metadata/title/labels and repository filename
inventories while deciding eligibility; full bytes are captured only after
an issue survives every screen. No obligation extraction, A/B/C/D
adjudication, transformability, or model invocation exists in this program.

Backend-equivalence authorization
  DATASET_B_ACQUISITION_BACKEND_EQUIVALENCE_AND_RESUME_FIX_AUTHORIZED
  - resume: HOLD records are NEVER completed; only CANDIDATE_CAPTURED and
    NO_CANDIDATE count as completed.
  - truncated-tree filename inventory: when the GitHub recursive tree is
    truncated, the blob-path inventory is derived from the exact-commit
    codeload tar.gz (headers/paths only; file contents never interpreted),
    preserving the observable function
      F(repo, base_sha) -> sorted blob-path inventory -> ACCEPT_RE ->
      lexicographically first match.
  An equivalence replay over completed S001-S031 must pass before this
  backend is used in production resume.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.parse
from collections import Counter
from pathlib import Path
from typing import Any

socket.setdefaulttimeout(60)

STUDY = Path(__file__).resolve().parents[2]
REPO_ROOT = STUDY.parent
UNIVERSE = STUDY / "dataset-b" / "SOURCE-UNIVERSE-RAW.json"
OUTPUT = STUDY / "dataset-b" / "acquisition"
INVENTORY_CACHE_PATH = OUTPUT / "cache" / "inventory-cache.json"
DEFAULT_CAPTURE_ROOT = REPO_ROOT.parent / (
    REPO_ROOT.name + "-dataset-b-captures"
) / "dataset-b"

AUTHORIZATION = "DATASET_B_ACQUISITION_BACKEND_EQUIVALENCE_AND_RESUME_FIX_AUTHORIZED"
FREEZE_COMMIT = "00fc58e5fc9bb26cf399722cfc03ad5e2fad6450"
PROTOCOL_SHA256 = "FA62CDA9D985005AEC0045FFB02DB8AD1987607982CA11F8810E68ED7DAE1A36"
UNIVERSE_AUDIT_SHA256 = "0004B844C100B38AB7A016572792B5E08EEABC005D0C8ADBC85546B8E29B4020"
UNIVERSE_RAW_SHA256 = "DEE76FCA2F69AE0423C2271A4DB235350DD4DC8A7A3BAF3830A37BEC10CC5D63"

sys.path.insert(0, str(STUDY / "dataset-a" / "tools"))
from acquire_dataset_a import (  # noqa: E402  (frozen sibling; inheritance)
    ACCEPT_RE,
    AcquisitionHold,
    GitHub,
    RepositoryNotFound,
    canonical_json_bytes,
    capture_candidate,
    find_base_commit,
    gh_token,
    hash_uncompressed_gzip,
    junk_reason,
    list_open_non_pr_issues,
    sha256_bytes,
    sha256_file,
    task_label_match,
    utc_now,
    verify_capture,
    write_gzip_json,
    write_json,
    write_text,
)


def git_blob_sha256(path: str) -> str:
    blob = subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "rev-parse", f"HEAD:{path}"],
        text=True,
    ).strip()
    data = subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "cat-file", "blob", blob]
    )
    return hashlib.sha256(data).hexdigest().upper()


def load_sources() -> list[dict[str, Any]]:
    raw = git_blob_sha256(
        "evidence-gated-task-sufficiency-00/dataset-b/SOURCE-UNIVERSE-RAW.json"
    )
    if raw != UNIVERSE_RAW_SHA256:
        raise RuntimeError(f"frozen SOURCE-UNIVERSE-RAW.json SHA mismatch: {raw}")
    audit = git_blob_sha256(
        "evidence-gated-task-sufficiency-00/dataset-b/SOURCE-UNIVERSE-AUDIT.md"
    )
    if audit != UNIVERSE_AUDIT_SHA256:
        raise RuntimeError(f"frozen SOURCE-UNIVERSE-AUDIT.md SHA mismatch: {audit}")
    records = json.loads(UNIVERSE.read_text(encoding="utf-8"))
    if len(records) != 216:
        raise RuntimeError(f"universe size != 216: {len(records)}")
    return sorted(records, key=lambda r: (r["domain"], r["order"]))


class InventoryCache:
    """(repository_id, base_commit_sha) -> inventory memoization (pure function)."""

    def __init__(self) -> None:
        self._data: dict[str, dict[str, Any]] = {}
        if INVENTORY_CACHE_PATH.is_file():
            try:
                self._data = json.loads(INVENTORY_CACHE_PATH.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self._data = {}

    @staticmethod
    def _key(repo_id: int, base_sha: str) -> str:
        return f"{repo_id}:{base_sha}"

    def get(self, repo_id: int, base_sha: str) -> dict[str, Any] | None:
        return self._data.get(self._key(repo_id, base_sha))

    def put(self, repo_id: int, base_sha: str, value: dict[str, Any]) -> None:
        self._data[self._key(repo_id, base_sha)] = value
        INVENTORY_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        INVENTORY_CACHE_PATH.write_text(
            json.dumps(self._data, ensure_ascii=False, sort_keys=True, indent=2)
            + "\n",
            encoding="utf-8",
            newline="\n",
        )


def download_tar_archive(github: GitHub, repo: str, base_sha: str) -> Path:
    """Download exact-commit codeload tar.gz to a temp path (headers only used)."""
    repo_parts = [urllib.parse.quote(part, safe="") for part in repo.split("/", 1)]
    archive_url = (
        f"https://codeload.github.com/{repo_parts[0]}/{repo_parts[1]}"
        f"/tar.gz/{urllib.parse.quote(base_sha, safe='')}"
    )
    fd, tmp_name = tempfile.mkstemp(prefix="b-inv-", suffix=".tar.gz")
    os.close(fd)  # close the handle so os.replace on Windows is not blocked
    tmp = Path(tmp_name)
    github.download(archive_url, tmp, stage="inventory_tar_download")
    return tmp


def inventory_from_tar(tar_path: Path) -> list[str]:
    """Blob-path inventory from tar headers only; file contents never read.

    Includes regular files and symlinks (both are Git blob entries); excludes
    directories. Strips exactly one generated archive root component.
    """
    names: list[str] = []
    with tarfile.open(tar_path, mode="r:gz") as archive:
        for member in archive:
            if member.isdir():
                continue
            if not (member.isreg() or member.issym()):
                continue
            parts = member.name.split("/", 1)
            if len(parts) == 2:
                names.append(parts[1])
            elif len(parts) == 1 and parts[0]:
                names.append(parts[0])
    return sorted(names)


def capture_with_tarball(
    github: GitHub,
    capture_root: Path,
    record: dict[str, Any],
    issue: dict[str, Any],
    inventory: list[str],
    tar_path: Path,
) -> dict[str, Any]:
    """Mirror of capture_candidate that reuses an already-downloaded tarball."""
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
            raise AcquisitionHold(
                "capture_comments", repo, "invalid comment JSON"
            ) from exc
        if not isinstance(comments, list):
            raise AcquisitionHold("capture_comments", repo, "comments were not a list")
        (comments_dir / f"page-{page:03d}.json").write_bytes(comments_raw)
        comment_count += len(comments)
        if len(comments) < 100:
            break
        page += 1

    write_gzip_json(mechanics_dir / "tree-filename-inventory.json.gz", inventory)
    archive_path = repo_dir / "tree.tar.gz"
    shutil.copyfile(tar_path, archive_path)
    try:
        with tarfile.open(archive_path, mode="r:gz") as archive:
            first_member = next(iter(archive), None)
            if first_member is None:
                raise tarfile.ReadError("empty archive")
    except (tarfile.TarError, OSError) as exc:
        raise AcquisitionHold(
            "capture_repository", str(archive_path), f"invalid tar.gz: {exc}"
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


def scan_source(
    github: GitHub,
    capture_root: Path,
    source: dict[str, Any],
    source_order: int,
    cache: InventoryCache,
) -> dict[str, Any]:
    record: dict[str, Any] = {
        "source_order": source_order,
        "domain": source["domain"],
        "order_within_domain": int(source["order"]),
        "proposed_slug": source["slug"],
        "repository_id": int(source["repository_id"]),
        "candidate_id": f"B{source_order:03d}",
        "semantic_contents_interpreted": "NO",
        "stage": "ACQUISITION",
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
    mechanics = OUTPUT / "mechanics" / f"S{source_order:03d}"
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
    chosen_tar: Path | None = None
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
        inventory, match, tar_path = inventory_for_base_with_tar(
            github, repo, record["repository_id"], base_sha, cache
        )
        entry["inventory_backend"] = cache.get(
            record["repository_id"], base_sha
        ).get("backend")
        if match is None:
            if tar_path is not None and tar_path.exists():
                tar_path.unlink()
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
        chosen_tar = tar_path
        record.update(
            {
                "result": "CANDIDATE_CAPTURED",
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

    if chosen_tar is not None:
        record["capture"] = capture_with_tarball(
            github, capture_root, record, chosen, chosen_inventory, chosen_tar
        )
        record["inventory_backend_for_capture"] = "TAR_HEADER_ENUMERATION"
    else:
        record["capture"] = capture_candidate(
            github, capture_root, record, chosen, chosen_inventory
        )
        record["inventory_backend_for_capture"] = "RECURSIVE_TREE"
    return record


def inventory_for_base_with_tar(
    github: GitHub,
    repo: str,
    repo_id: int,
    base_sha: str,
    cache: InventoryCache,
) -> tuple[list[str], str | None, Path | None]:
    cached = cache.get(repo_id, base_sha)
    if cached is not None:
        return (
            list(cached["inventory"]),
            cached.get("first_match"),
            None,
        )
    commit = github.api_json(
        f"/repos/{repo}/git/commits/{base_sha}", stage="tree_inventory"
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
        matches = sorted(name for name in names if ACCEPT_RE.search(name))
        first_match = matches[0] if matches else None
        cache.put(
            repo_id,
            base_sha,
            {"inventory": names, "first_match": first_match, "backend": "RECURSIVE_TREE"},
        )
        return names, first_match, None

    tar_path = download_tar_archive(github, repo, base_sha)
    try:
        names = inventory_from_tar(tar_path)
    finally:
        # keep the tar for capture reuse only if it survives the screen; the
        # caller decides. If it fails the screen, delete it now.
        pass
    matches = sorted(name for name in names if ACCEPT_RE.search(name))
    first_match = matches[0] if matches else None
    cache.put(
        repo_id,
        base_sha,
        {
            "inventory": names,
            "first_match": first_match,
            "backend": "TAR_HEADER_ENUMERATION",
        },
    )
    return names, first_match, tar_path


def run(capture_root: Path) -> int:
    sources = load_sources()
    token = gh_token()
    github = GitHub(token)
    cache = InventoryCache()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    sources_dir = OUTPUT / "sources"
    sources_dir.mkdir(parents=True, exist_ok=True)

    records: list[dict[str, Any]] = []
    completed: set[int] = set()
    for p in sources_dir.glob("S*.json"):
        rec = json.loads(p.read_text(encoding="utf-8"))
        if rec.get("result") in {"CANDIDATE_CAPTURED", "NO_CANDIDATE"}:
            completed.add(int(p.stem[1:]))
    # A HOLD record is NEVER completed: infrastructure failure must not
    # advance the scan; the source is re-run deterministically from scratch.
    hold_sources = [
        int(p.stem[1:])
        for p in sources_dir.glob("S*.json")
        if json.loads(p.read_text(encoding="utf-8")).get("result") == "HOLD"
    ]
    if hold_sources:
        print(
            f"HOLD sources will be re-run: {sorted(hold_sources)}",
            flush=True,
        )

    terminal = "DATASET_B_ACQUISITION_RUNNING"
    hold = None
    for order, source in enumerate(sources, start=1):
        if order in completed:
            records.append(
                json.loads((sources_dir / f"S{order:03d}.json").read_text(encoding="utf-8"))
            )
            print(f"[resume] S{order:03d} already completed", flush=True)
            continue
        try:
            record = scan_source(github, capture_root, source, order, cache)
        except AcquisitionHold as exc:
            record = {
                "source_order": order,
                "domain": source["domain"],
                "order_within_domain": int(source["order"]),
                "proposed_slug": source["slug"],
                "repository_id": int(source["repository_id"]),
                "candidate_id": f"B{order:03d}",
                "stage": "ACQUISITION",
                "result": "HOLD",
                "hold_stage": exc.stage,
                "hold_url": exc.url,
                "hold_detail": exc.detail,
                "semantic_contents_interpreted": "NO",
            }
            write_json(sources_dir / f"S{order:03d}.json", record)
            records.append(record)
            hold = exc
            terminal = (
                "HOLD_DATASET_B_CAPTURE_INCOMPLETE"
                if exc.stage.startswith("capture")
                else "HOLD_DATASET_B_ACQUISITION_FAILURE"
            )
            break
        write_json(sources_dir / f"S{order:03d}.json", record)
        records.append(record)
        status = record["result"]
        print(
            f"S{order:03d} {source['slug']} -> {status} "
            f"({record.get('reason', '') or record.get('issue_number', '')}) "
            f"api={github.api_calls}",
            flush=True,
        )
    else:
        terminal = "DATASET_B_ACQUISITION_COMPLETE"

    write_json(OUTPUT / "ACQUISITION-TRACE.json", records)
    return 0 if terminal == "DATASET_B_ACQUISITION_COMPLETE" else 3


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture-root", type=Path, default=DEFAULT_CAPTURE_ROOT)
    args = parser.parse_args()
    try:
        return run(args.capture_root.resolve())
    except AcquisitionHold as exc:
        print(f"UNEXPECTED_HOLD {exc.stage}: {exc.detail}", file=sys.stderr, flush=True)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
