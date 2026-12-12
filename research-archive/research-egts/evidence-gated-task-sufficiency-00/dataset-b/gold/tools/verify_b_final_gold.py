#!/usr/bin/env python3
"""Offline consistency verifier for frozen Dataset B B-ORIGINAL-FINAL-GOLD.

Machine-independent identity verification:
  - every file identity is verified against COMMITTED bytes
    (git show HEAD:path), identical on any checkout;
  - the two files with a frozen working-tree CRLF variant
    (resolver-clean RESOLUTION-RECORDS, adjudicator-2-blind) accept an
    EXPLICIT frozen identity set {canonical committed SHA, known variant
    SHA}; the known variant is a hard-coded frozen value, never derived
    from the run machine;
  - artifact pins (manifest / audit / resolver-clean embedded pins) must
    belong to those explicit sets.

Also checks: per-workload record hash + field-level promotion; manifest
per-entry metadata; aggregate n/class/fractions/per-domain/dispositions
(incl. explicit THIRD_SYNTHESIS=0); pre-resolution agreement/kappa;
GOLD-AGGREGATE.md summary + per-domain table + agreement/kappa lines;
audit provenance.

--lf-sim reads every input from committed bytes (simulating a fresh LF
checkout) and must yield the same PASS.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

GOLD = Path(__file__).resolve().parents[1]
REPO = GOLD.parents[2]

# Explicit frozen identity sets (canonical committed-LF SHA, frozen
# working-tree CRLF variant SHA where one exists).
FROZEN_IDS = {
    "evidence-gated-task-sufficiency-00/dataset-b/gold/resolver-clean/RESOLUTION-RECORDS.json": (
        "4806A6139A7599AEB3F1B6D4E294F9D1C3787F5AA658B83B0567BA916E109955",
        "D0D042C6593A01CEB4D046F9393941B873EE492A26BD1FF58E8FFA5A4BFBB63D",
    ),
    "evidence-gated-task-sufficiency-00/dataset-b/gold/adjudicator-2-blind/INITIAL-ADJUDICATION.json": (
        "116AF2870229F14FD9078EAF4C0C60CDEAA3E61D941DE9B9D1DB3B6C6C7F4E63",
        "5DB9843CB318E247471B4D55FD2A26A402EFD872DE9F7F8B6F6F663285C662E4",
    ),
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def committed_bytes(rel: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
        check=True,
    ).stdout


def rel(path: Path) -> str:
    return str(path.relative_to(REPO)).replace("\\", "/")


def committed_sha(path: Path) -> str:
    return sha256_bytes(committed_bytes(rel(path)))


def load(path: Path, lf_sim: bool):
    data = committed_bytes(rel(path)) if lf_sim else path.read_bytes()
    return json.loads(data.decode("utf-8"))


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> None:
    lf_sim = "--lf-sim" in sys.argv
    gold = GOLD
    final = gold / "final"
    inputs = load(gold / "B-ORIGINAL-INPUT-MANIFEST.json", lf_sim)["records"]
    resolution = load(gold / "resolver-clean" / "RESOLUTION-RECORDS.json", lf_sim)
    comparison = load(gold / "PRE-RESOLUTION-COMPARISON-BLIND.json", lf_sim)
    manifest = load(final / "FINAL-GOLD-MANIFEST.json", lf_sim)
    aggregate = load(final / "GOLD-AGGREGATE.json", lf_sim)
    audit = load(final / "GOLD-AUDIT.json", lf_sim)
    aggregate_md = (
        committed_bytes(rel(final / "GOLD-AGGREGATE.md")).decode("utf-8")
        if lf_sim
        else (final / "GOLD-AGGREGATE.md").read_text(encoding="utf-8")
    )
    hash_path = final / "FINAL-GOLD-HASHES.sha256"
    hash_text = (
        committed_bytes(rel(hash_path)).decode("utf-8")
        if lf_sim
        else hash_path.read_text(encoding="utf-8")
    )
    hash_lines = [
        line.split("  ", 1)
        for line in hash_text.splitlines()
        if line
    ]
    require(
        len(inputs)
        == len(resolution["records"])
        == len(manifest["records"])
        == len(hash_lines)
        == 186,
        "record cardinality mismatch",
    )

    # Identity helpers: pinned value must be in the explicit frozen set,
    # and the current committed bytes must equal the canonical SHA.
    def check_identity(path: Path, pinned: str, label: str) -> None:
        cur = committed_sha(path).upper()
        key = rel(path)
        if key in FROZEN_IDS:
            canonical, variant = FROZEN_IDS[key]
            require(cur == canonical, f"{label}: committed bytes != canonical {canonical}")
            require(
                (pinned or "").upper() in {canonical, variant},
                f"{label}: pinned {pinned} not in frozen identity set",
            )
        else:
            require((pinned or "").upper() == cur, f"{label}: pinned != committed {cur}")

    rc_path = gold / "resolver-clean" / "RESOLUTION-RECORDS.json"
    a1_path = gold / "adjudicator-1" / "INITIAL-ADJUDICATION.json"
    a2_path = gold / "adjudicator-2-blind" / "INITIAL-ADJUDICATION.json"
    cmp_path = gold / "PRE-RESOLUTION-COMPARISON-BLIND.json"
    check_identity(rc_path, manifest["resolution_records_sha256"], "resolution")
    check_identity(a1_path, resolution["adjudicator_1_sha256"], "adjudicator 1")
    check_identity(a2_path, resolution["adjudicator_2_sha256"], "adjudicator 2-blind")
    check_identity(cmp_path, resolution["comparison_sha256"], "comparison")
    check_identity(hash_path, manifest["final_gold_hashes_sha256"], "hash-manifest")

    classes: Counter[str] = Counter()
    dispositions: Counter[str] = Counter()
    domains: dict[str, Counter[str]] = defaultdict(Counter)
    valid_count = 0
    for source, resolved, indexed, (expected_hash, relative) in zip(
        inputs, resolution["records"], manifest["records"], hash_lines
    ):
        wid = source["workload_id"]
        require(
            resolved["workload_id"] == indexed["workload_id"] == wid,
            f"order mismatch: {wid}",
        )
        require(relative == f"workloads/{wid}.json", f"hash path mismatch: {wid}")
        record_path = final / relative
        record_committed = committed_sha(record_path).upper()
        require(
            record_committed == expected_hash.upper() == indexed["record_sha256"].upper(),
            f"record hash mismatch: {wid}",
        )
        record = load(record_path, lf_sim)

        require(record["class"] == resolved["class"] == indexed["class"], f"class mismatch: {wid}")
        require(
            record["candidate_obligations"] == resolved["candidate_obligations"],
            f"obligation mismatch: {wid}",
        )
        require(
            record["valid_obligation_ids"] == resolved["valid_obligation_ids"],
            f"valid ids mismatch: {wid}",
        )
        require(
            record["valid_obligation_count"] == resolved["valid_obligation_count"],
            f"valid count mismatch: {wid}",
        )
        require(record["gate_traces"] == resolved["gate_traces"], f"gate mismatch: {wid}")
        require(
            record["unresolved_outcome_changing_judgments"]
            == resolved["unresolved_outcome_changing_judgments"],
            f"unresolved mismatch: {wid}",
        )
        require(
            record["class_name"] == resolved["class_name"]
            and record["decision_branch"] == resolved["decision_branch"]
            and record["supporting_material_consulted"]
            == resolved["supporting_material_consulted"]
            and record["adjudication_note"] == resolved["adjudication_note"],
            f"canonical field mismatch: {wid}",
        )
        require(
            record["resolution"]["resolution_disposition"]
            == resolved["resolution_disposition"]
            and record["resolution"]["resolution_basis"] == resolved["resolution_basis"]
            and record["resolution"]["initial_adjudicator_1_class"]
            == resolved["initial_adjudicator_1_class"]
            and record["resolution"]["initial_adjudicator_2_blind_class"]
            == resolved["initial_adjudicator_2_blind_class"]
            and record["resolution"]["disagreement_dimensions"]
            == resolved["disagreement_dimensions"],
            f"resolution mismatch: {wid}",
        )
        require(
            record["domain"] == source["domain"]
            and record["repository_id"] == source["repository_id"]
            and record["bundle_manifest_sha256"] == source["bundle_manifest_sha256"],
            f"gold metadata mismatch: {wid}",
        )
        require(
            indexed["candidate_id"] == record["candidate_id"] == source["candidate_id"],
            f"manifest candidate_id mismatch: {wid}",
        )
        require(
            indexed["repository"] == record["repository"] == source["repository"],
            f"manifest repository mismatch: {wid}",
        )
        require(
            indexed["issue_number"] == record["issue_number"] == source["issue_number"],
            f"manifest issue mismatch: {wid}",
        )
        require(
            indexed["domain"] == record["domain"] == source["domain"],
            f"manifest domain mismatch: {wid}",
        )
        require(
            indexed["valid_obligation_count"]
            == record["valid_obligation_count"]
            == resolved["valid_obligation_count"],
            f"manifest valid count mismatch: {wid}",
        )
        require(
            indexed["resolution_disposition"]
            == record["resolution"]["resolution_disposition"]
            == resolved["resolution_disposition"],
            f"manifest disposition mismatch: {wid}",
        )
        require(
            record["model_experiment_outputs_consulted"] == "NO",
            f"model boundary mismatch: {wid}",
        )
        classes[record["class"]] += 1
        dispositions[record["resolution"]["resolution_disposition"]] += 1
        domains[source["domain"]][record["class"]] += 1
        valid_count += record["valid_obligation_count"]

    expected_counts = {key: classes[key] for key in "ABCD"}
    expected_dispositions = {key: dispositions[key] for key in sorted(dispositions)}
    for disp in (
        "ADOPT_ADJUDICATOR_1",
        "ADOPT_ADJUDICATOR_2_BLIND",
        "THIRD_SYNTHESIS",
    ):
        expected_dispositions.setdefault(disp, 0)

    require(aggregate["n"] == 186, "aggregate n mismatch")
    require(
        aggregate["class_counts"] == manifest["class_counts"] == expected_counts,
        "aggregate class mismatch",
    )
    require(
        aggregate["valid_obligation_count"]
        == manifest["valid_obligation_count"]
        == valid_count,
        "aggregate valid obligation mismatch",
    )
    require(
        aggregate["class_fractions"]
        == {key: expected_counts[key] / 186 for key in "ABCD"},
        "aggregate class fractions mismatch",
    )
    require(
        aggregate["per_domain_counts"]
        == {
            domain: {key: counts[key] for key in "ABCD"}
            for domain, counts in sorted(domains.items())
        },
        "aggregate per-domain mismatch",
    )
    require(
        aggregate["resolution_disposition_counts"] == dict(sorted(expected_dispositions.items())),
        "aggregate disposition counts mismatch (THIRD_SYNTHESIS must be explicit 0)",
    )
    require(
        aggregate["pre_resolution_exact_class_agreement_count"]
        == comparison["exact_class_agreement_count"]
        and aggregate["pre_resolution_exact_class_agreement"]
        == comparison["exact_class_agreement"]
        and aggregate["pre_resolution_cohens_kappa"] == comparison["cohens_kappa"],
        "aggregate pre-resolution metrics mismatch",
    )

    md_block = re.search(r"```text\n(.*?)\n```", aggregate_md, re.S)
    require(md_block is not None, "aggregate md missing summary block")
    md_lines = md_block.group(1).splitlines()
    require(any(line.strip() == "n : 186" for line in md_lines), "aggregate md n mismatch")
    for key in "ABCD":
        require(
            any(
                line.strip()
                == f"{key} : {expected_counts[key]}/186 ({expected_counts[key] / 186:.6f})"
                for line in md_lines
            ),
            f"aggregate md {key} mismatch",
        )
    require(
        any(line.strip() == f"valid obligations : {valid_count}" for line in md_lines),
        "aggregate md valid obligations mismatch",
    )
    require(
        any(
            line.strip()
            == f"pre-resolution exact class agreement : {comparison['exact_class_agreement_count']}/186 ({comparison['exact_class_agreement']:.6f})"
            for line in md_lines
        ),
        "aggregate md agreement line mismatch",
    )
    require(
        any(
            line.strip()
            == f"pre-resolution Cohen's kappa : {comparison['cohens_kappa']:.6f}"
            for line in md_lines
        ),
        "aggregate md kappa line mismatch",
    )
    md_table = aggregate_md.split("| domain | A | B | C | D | total |")[-1]
    for domain, counts in sorted(domains.items()):
        require(
            f"| {domain} | {counts['A']} | {counts['B']} | {counts['C']} | {counts['D']} | {sum(counts.values())} |"
            in md_table,
            f"aggregate md domain row mismatch: {domain}",
        )

    require(all(value is True for value in audit["checks"].values()), "audit failed check")
    check_identity(rc_path, audit["resolution_records_sha256"], "audit resolution")
    check_identity(
        gold / "B-ORIGINAL-INPUT-MANIFEST.json",
        audit["input_manifest_sha256"],
        "audit input manifest",
    )
    check_identity(cmp_path, audit["comparison_sha256"], "audit comparison")
    check_identity(a1_path, audit["adjudicator_1_sha256"], "audit adjudicator 1")
    check_identity(a2_path, audit["adjudicator_2_sha256"], "audit adjudicator 2-blind")
    check_identity(
        final / "FINAL-GOLD-MANIFEST.json",
        audit["final_gold_manifest_sha256"],
        "audit final manifest",
    )
    check_identity(hash_path, audit["final_gold_hashes_sha256"], "audit final hashes")

    mode = "LF-SIM" if lf_sim else "WORKING-TREE"
    print(f"final_gold_verification=PASS [{mode}]")
    print("records=186")
    print("counts=" + ",".join(f"{key}:{classes[key]}" for key in "ABCD"))
    print(f"valid_obligations={valid_count}")
    print("dispositions=" + json.dumps(dict(sorted(expected_dispositions.items()))))


if __name__ == "__main__":
    main()
