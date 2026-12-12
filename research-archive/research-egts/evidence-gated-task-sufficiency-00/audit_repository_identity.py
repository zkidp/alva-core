#!/usr/bin/env python3
"""Canonicalize Dataset A repository identities using GitHub repo-page metadata.

This audit intentionally reads repository-level metadata only.  It never calls
an issues endpoint, enumerates issues, reads issue semantics, performs gold
adjudication, acquires Dataset B, or runs a model.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import html
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path


REPO_PATTERN = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
REPOSITORY_ID_PATTERN = re.compile(
    r'<meta name="octolytics-dimension-repository_id" content="(\d+)"'
)
REPOSITORY_NWO_PATTERN = re.compile(
    r'<meta name="octolytics-dimension-repository_nwo" content="([^"]+)"'
)
RULING_ID = "PROTOCOL_OWNER_RULING_DATASET_A_UNRESOLVED_PRIOR_SOURCE_TOKEN_00"
BOUNDED_PASS = "PASS_BOUNDED_IDENTITY_NOVELTY_WITH_1_UNRESOLVED_PRIOR_SOURCE_TOKEN"
RULED_UNRESOLVED_PRIOR_SOURCE_TOKENS = {"mileusna/ical"}


def normalize_repo_token(value: str) -> str:
    normalized = value.strip().casefold()
    if normalized.startswith("https://github.com/"):
        normalized = normalized[len("https://github.com/") :]
    normalized = normalized.strip("/")
    if normalized.endswith(".git"):
        normalized = normalized[:-4]
    return normalized


def parse_proposed(protocol_text: str) -> list[dict[str, object]]:
    section = protocol_text.split("## 3. Source universe", 1)[1].split("## 4.", 1)[0]
    domain = None
    rows: list[dict[str, object]] = []
    for line in section.splitlines():
        match_domain = re.fullmatch(r"([A-Za-z0-9/ -]+) \(12\):", line.strip())
        if match_domain:
            domain = match_domain.group(1)
            continue
        match_repo = re.fullmatch(r"\s*(\d+)\.\s+([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)\s*", line)
        if match_repo and domain:
            rows.append(
                {
                    "scope": "proposed",
                    "domain": domain,
                    "order_within_domain": int(match_repo.group(1)),
                    "proposed_slug": match_repo.group(2),
                }
            )
    if len(rows) != 108:
        raise ValueError(f"expected 108 proposed slugs, parsed {len(rows)}")
    return rows


def parse_prior(audit_text: str) -> list[dict[str, object]]:
    proposed_27 = audit_text.split("proposed source universe (27):", 1)[1].split(
        "prior workload/source-universe repositories (48, expanded):", 1
    )[0]
    prior_48 = audit_text.split(
        "prior workload/source-universe repositories (48, expanded):", 1
    )[1].split("intersection:", 1)[0]
    groups = [
        ("eligibility_universe_27", REPO_PATTERN.findall(proposed_27)),
        ("expanded_prior_48", REPO_PATTERN.findall(prior_48)),
    ]
    rows: list[dict[str, object]] = []
    for origin, slugs in groups:
        for index, slug in enumerate(slugs, start=1):
            rows.append(
                {
                    "scope": "prior",
                    "prior_origin": origin,
                    "order_within_origin": index,
                    "proposed_slug": slug,
                }
            )
    if len(rows) != 75:
        raise ValueError(f"expected 75 prior slugs, parsed {len(rows)}")
    return rows


def resolve_repository(slug: str, attempts: int = 4) -> dict[str, object]:
    url = f"https://github.com/{slug}"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "text/html",
            "User-Agent": "ALVA-repository-identity-audit/1.0",
        },
    )
    last_error = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                body = response.read().decode("utf-8", errors="replace")
                effective_url = response.geturl()
                status = response.status
            id_match = REPOSITORY_ID_PATTERN.search(body)
            nwo_match = REPOSITORY_NWO_PATTERN.search(body)
            if not id_match or not nwo_match:
                raise RuntimeError("repository metadata tags not found")
            canonical = html.unescape(nwo_match.group(1))
            if slug == canonical:
                redirect_status = "CANONICAL_AT_FREEZE"
            elif slug.casefold() == canonical.casefold():
                redirect_status = "CANONICAL_CASE_NORMALIZED"
            else:
                redirect_status = "REDIRECTED_ALIAS"
            return {
                "repository_id": int(id_match.group(1)),
                "canonical_full_name": canonical,
                "effective_url": effective_url,
                "http_status": status,
                "redirect_status": redirect_status,
            }
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return {
                    "repository_id": None,
                    "canonical_full_name": None,
                    "effective_url": url,
                    "http_status": 404,
                    "redirect_status": "UNRESOLVED_NOT_FOUND",
                }
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(1.5 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"failed to resolve {slug}: {last_error}")


def markdown_table(rows: list[dict[str, object]], proposed: bool) -> str:
    if proposed:
        header = (
            "| Domain | Order | Proposed slug | Repository ID | "
            "Canonical full name | Status |\n"
            "|---|---:|---|---:|---|---|\n"
        )
        lines = [
            f"| {row['domain']} | {row['order_within_domain']} | "
            f"`{row['proposed_slug']}` | {row['repository_id'] or 'UNRESOLVED'} | "
            f"`{row['canonical_full_name'] or 'UNRESOLVED'}` | {row['redirect_status']} |"
            for row in rows
        ]
    else:
        header = (
            "| Prior origin | Order | Recorded slug | Repository ID | "
            "Canonical full name | Status |\n"
            "|---|---:|---|---:|---|---|\n"
        )
        lines = [
            f"| {row['prior_origin']} | {row['order_within_origin']} | "
            f"`{row['proposed_slug']}` | {row['repository_id'] or 'UNRESOLVED'} | "
            f"`{row['canonical_full_name'] or 'UNRESOLVED'}` | {row['redirect_status']} |"
            for row in rows
        ]
    return header + "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--date", default=dt.date.today().isoformat())
    args = parser.parse_args()

    study = Path(__file__).resolve().parent
    repo = study.parent
    protocol_path = study / "DATASET-A-PROTOCOL-DRAFT.md"
    prior_audit_path = repo / "normative-boundary-eligibility-00" / "SOURCE-UNIVERSE-NOVELTY-AUDIT.md"
    proposed = parse_proposed(protocol_path.read_text(encoding="utf-8"))
    prior = parse_prior(prior_audit_path.read_text(encoding="utf-8"))
    all_rows = proposed + prior

    unique_slugs = list(dict.fromkeys(str(row["proposed_slug"]) for row in all_rows))
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        resolved_values = list(executor.map(resolve_repository, unique_slugs))
    resolved = dict(zip(unique_slugs, resolved_values, strict=True))
    for row in all_rows:
        row.update(resolved[str(row["proposed_slug"])])

    proposed_unresolved = [row for row in proposed if row["repository_id"] is None]
    prior_unresolved = [row for row in prior if row["repository_id"] is None]
    proposed_ids = [int(row["repository_id"]) for row in proposed if row["repository_id"] is not None]
    prior_ids = [int(row["repository_id"]) for row in prior if row["repository_id"] is not None]
    duplicate_ids = sorted({value for value in proposed_ids if proposed_ids.count(value) > 1})
    novelty_ids = sorted(set(proposed_ids) & set(prior_ids))
    proposed_canonical = {
        str(row["canonical_full_name"]).casefold()
        for row in proposed
        if row["canonical_full_name"] is not None
    }
    prior_canonical = {
        str(row["canonical_full_name"]).casefold()
        for row in prior
        if row["canonical_full_name"] is not None
    }
    novelty_names = sorted(proposed_canonical & prior_canonical)
    unresolved_tokens = {
        normalize_repo_token(str(row["proposed_slug"])) for row in prior_unresolved
    }
    proposed_slug_tokens = {
        normalize_repo_token(str(row["proposed_slug"])) for row in proposed
    }
    proposed_canonical_tokens = {
        normalize_repo_token(str(row["canonical_full_name"]))
        for row in proposed
        if row["canonical_full_name"] is not None
    }
    unresolved_token_slug_conflicts = sorted(unresolved_tokens & proposed_slug_tokens)
    unresolved_token_canonical_conflicts = sorted(
        unresolved_tokens & proposed_canonical_tokens
    )
    unresolved_token_guard_pass = (
        not unresolved_token_slug_conflicts
        and not unresolved_token_canonical_conflicts
    )
    ruling_applies = unresolved_tokens == {
        normalize_repo_token(value)
        for value in RULED_UNRESOLVED_PRIOR_SOURCE_TOKENS
    }
    redirected_proposed = [row for row in proposed if row["redirect_status"] == "REDIRECTED_ALIAS"]
    redirected_prior = [row for row in prior if row["redirect_status"] == "REDIRECTED_ALIAS"]
    case_normalized_proposed = [
        row for row in proposed if row["redirect_status"] == "CANONICAL_CASE_NORMALIZED"
    ]
    case_normalized_prior = [
        row for row in prior if row["redirect_status"] == "CANONICAL_CASE_NORMALIZED"
    ]

    terminal = (
        BOUNDED_PASS
        if (
            len(proposed_ids) == 108
            and len(set(proposed_ids)) == 108
            and not novelty_ids
            and ruling_applies
            and unresolved_token_guard_pass
        )
        else "HOLD_DATASET_A_PROTOCOL_FREEZE_PENDING_CANONICAL_REPOSITORY_IDENTITY_LOCK"
    )
    result = {
        "schema_version": 2,
        "audit_date": args.date,
        "scope": "GitHub repository metadata only; no issue enumeration or semantics",
        "source_identity_rule": "github_repository_id + canonical_full_name_at_freeze",
        "authoritative_identity": "github_repository_id",
        "protocol_owner_ruling": {
            "id": RULING_ID,
            "unresolved_prior_source_tokens": sorted(unresolved_tokens),
            "classification": "UNRESOLVED_PRIOR_SOURCE_TOKEN",
            "excluded_classification": "PRIOR_REPOSITORY_IDENTITY",
            "no_hypothetical_identity_claim": True,
            "no_name_inference": True,
        },
        "prior_identity_partition": {
            "prior_repository_identities": len(set(prior_ids)),
            "unresolved_prior_source_tokens": sorted(unresolved_tokens),
        },
        "summary": {
            "proposed_slug_count": len(proposed),
            "proposed_resolved_count": len(proposed_ids),
            "proposed_unresolved_slugs": [row["proposed_slug"] for row in proposed_unresolved],
            "proposed_unique_repository_ids": len(set(proposed_ids)),
            "prior_slug_count": len(prior),
            "prior_resolved_count": len(prior_ids),
            "prior_unresolved_slugs": [row["proposed_slug"] for row in prior_unresolved],
            "prior_unique_repository_ids": len(set(prior_ids)),
            "proposed_duplicate_repository_ids": duplicate_ids,
            "proposed_prior_repository_id_intersection": novelty_ids,
            "proposed_prior_canonical_name_intersection": novelty_names,
            "redirected_proposed_alias_count": len(redirected_proposed),
            "redirected_prior_alias_count": len(redirected_prior),
            "case_normalized_proposed_count": len(case_normalized_proposed),
            "case_normalized_prior_count": len(case_normalized_prior),
            "unresolved_token_slug_conflicts": unresolved_token_slug_conflicts,
            "unresolved_token_canonical_name_conflicts": unresolved_token_canonical_conflicts,
            "unresolved_token_exact_name_guard": (
                "PASS" if unresolved_token_guard_pass else "FAIL"
            ),
            "result": terminal,
        },
        "proposed": proposed,
        "prior": prior,
    }
    json_path = study / "SOURCE-IDENTITY-AUDIT.json"
    json_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summary = result["summary"]
    md = f"""# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Dataset A Source Identity Audit

```text
status : {summary['result']}
date   : {args.date}
scope  : GitHub repository metadata only
```

## Authorization boundary

```text
repository metadata      : AUTHORIZED AND USED
issue enumeration        : NOT AUTHORIZED; NOT PERFORMED
issue semantics          : NOT AUTHORIZED; NOT PERFORMED
gold adjudication        : NOT AUTHORIZED; NOT PERFORMED
Dataset B acquisition    : NOT AUTHORIZED; NOT PERFORMED
model runs               : NOT AUTHORIZED; NOT PERFORMED
```

## Frozen source-identity rule

```text
SOURCE_IDENTITY := github_repository_id + canonical_full_name_at_freeze

github_repository_id is the authoritative identity.
canonical_full_name_at_freeze is descriptive metadata.
proposed_slug is retained as input_alias / historical_slug.

A later rename that preserves github_repository_id does not change the
frozen source identity. Repository deletion or inaccessibility at Dataset A
acquisition remains governed by the existing SOURCE_UNAVAILABLE /
NO_CANDIDATE and acquisition-failure rules.

If multiple proposed slugs resolve to the same github_repository_id,
the protocol universe is invalid -> HOLD.
```

## Protocol-owner ruling

```text
{RULING_ID}

A frozen source-universe token that failed repository resolution at its
historical acquisition point, produced no candidate workload, produced no
repository/issue byte capture, and has no authoritative GitHub repository ID
in frozen evidence is classified as UNRESOLVED_PRIOR_SOURCE_TOKEN, not as
PRIOR_REPOSITORY_IDENTITY.

PRIOR_REPOSITORY_IDENTITIES       = 74 authoritative GitHub repository IDs
UNRESOLVED_PRIOR_SOURCE_TOKENS    = {{ mileusna/ical }}
PROPOSED_REPOSITORY_IDENTITIES    = 108 authoritative GitHub repository IDs
```

## Mechanical result

```text
proposed slugs                         : {summary['proposed_slug_count']}
resolved proposed repository IDs       : {summary['proposed_resolved_count']}
unresolved proposed slugs               : {summary['proposed_unresolved_slugs'] or 'EMPTY'}
unique proposed repository IDs         : {summary['proposed_unique_repository_ids']}
recorded prior source tokens            : {summary['prior_slug_count']}
PRIOR_REPOSITORY_IDENTITIES             : {summary['prior_unique_repository_ids']}
UNRESOLVED_PRIOR_SOURCE_TOKENS          : {summary['prior_unresolved_slugs'] or 'EMPTY'}
proposed duplicate repository IDs      : {summary['proposed_duplicate_repository_ids'] or 'EMPTY'}
proposed IDs intersect prior identities : {summary['proposed_prior_repository_id_intersection'] or 'EMPTY'}
canonical-name intersection             : {summary['proposed_prior_canonical_name_intersection'] or 'EMPTY'}
unresolved-token proposed-slug conflicts: {summary['unresolved_token_slug_conflicts'] or 'EMPTY'}
unresolved-token canonical conflicts    : {summary['unresolved_token_canonical_name_conflicts'] or 'EMPTY'}
unresolved-token exact-name guard       : {summary['unresolved_token_exact_name_guard']}
redirected proposed aliases             : {summary['redirected_proposed_alias_count']}
redirected prior aliases                : {summary['redirected_prior_alias_count']}
case-normalized proposed slugs           : {summary['case_normalized_proposed_count']}
case-normalized prior slugs              : {summary['case_normalized_prior_count']}
result                                  : {summary['result']}
```

## Bounded novelty claim

> The 108 proposed repositories have 108 unique GitHub repository IDs, with
> no intersection against all 74 prior repository identities recoverable from
> frozen evidence. One historical frozen source token, `mileusna/ical`, never
> resolved to a repository during its prior acquisition and has no recoverable
> authoritative repository ID; it is therefore retained separately as an
> unresolved prior source token rather than silently assigned or inferred an
> identity. No repository-identity disjointness claim is made for that
> unresolved token.

```text
No claim is made about the hypothetical historical GitHub identity, if any,
of mileusna/ical. No identity is inferred from names, search results, or
supporting material.

The unresolved-token exact-name guard prevents explicit token reuse only. It
is not repository-identity evidence and is not used as a novelty substitute.
```

## Redirected proposed aliases

"""
    if redirected_proposed:
        md += "| Proposed slug | Repository ID | Canonical full name |\n|---|---:|---|\n"
        md += "\n".join(
            f"| `{row['proposed_slug']}` | {row['repository_id']} | `{row['canonical_full_name']}` |"
            for row in redirected_proposed
        )
        md += "\n"
    else:
        md += "```text\nNONE\n```\n"

    md += "\n## Proposed Dataset A universe (fixed 9 x 12 order)\n\n"
    md += markdown_table(proposed, proposed=True)
    md += "\n\n## Prior universe (75 recorded slugs)\n\n"
    md += markdown_table(prior, proposed=False)
    md += "\n\n## Replay\n\n```powershell\npython evidence-gated-task-sufficiency-00/audit_repository_identity.py --date " + args.date + "\n```\n"
    md += "\nThe machine-readable companion is `SOURCE-IDENTITY-AUDIT.json`.\n"
    (study / "SOURCE-IDENTITY-AUDIT.md").write_text(md, encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if summary["result"] == BOUNDED_PASS else 2


if __name__ == "__main__":
    raise SystemExit(main())
