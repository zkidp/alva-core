#!/usr/bin/env python3
"""00A pre-run unified freeze verifier (fail-closed).

Recomputes every frozen identity from COMMITTED bytes (git show HEAD:<path>)
and fails unless everything matches. It never trusts the SHA strings in
this script's constants; it recomputes and compares.

Checks:
  1. Four pre-run artifacts: committed-bytes SHA-256 == frozen pins.
  2. C1-C4 canonical prompt SHA-256 (recomputed from the committed
     PROMPT-REGISTRY markers + USER_TEMPLATE) == pinned hashes.
  3. Dataset A frozen identities unchanged:
     FINAL-GOLD-MANIFEST.json / FINAL-GOLD-HASHES.sha256 committed SHAs,
     n=90, class counts A26/B57/C7/D0, valid obligations 102.
  4. Planned execution identity: 90 tasks x 3 models x 4 conditions x
     3 runs = 3240 runs.
  5. Model-set + DeepSeek versioning constants present in the committed
     MODEL-MANIFEST.
  6. No model-output artifacts exist:
     6a. committed Git tree scan (git ls-tree -r HEAD)
     6b. working-tree / untracked filesystem scan
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


PACKET = Path(__file__).resolve().parent
REPO = PACKET.parent

FOUR_PINS = {
    "MODEL-MANIFEST.md": (
        "F424D183978DF82E680D9C81A8DF3DCC07F7F111EFEDE8468542AE6FD1837828"
    ),
    "PROMPT-REGISTRY.md": (
        "AC6E267E51EEAEDB10B1A4AD3F6CB930CDC598B7C77B5C50DAC5E44CDA3F25A0"
    ),
    "ANALYSIS-PLAN.md": (
        "C724EDA5961787EDED43E92BF6F5C81E57B5C5BD949D0D870B68AEC81AD1ABBD"
    ),
    "MODEL-DATA-CONTAMINATION-RISK-AUDIT.md": (
        "0C8E3751815954E581E465D9DACC7E90F443EA73F7C9C87481D9B26DE350049E"
    ),
}

PROMPT_PINS = {
    1: "CBABE4448F96CC9928F89E55CFB4B25A88FDF20F8837A1053914DCB1742C16AD",
    2: "72787141BE4B8ABCFFDAED42D50C8D94CAA233CB7E23E22B635D7C019E8758EB",
    3: "A071AE4F6588B3FBDC44BC0918B1EC4DA502709EC5C2F39E252576A1CD30F290",
    4: "AEB2A426AC42FC3DA601736DFB30B7EED353A969204A45B22E09D2F4C96E1945",
}

DATASET_A_PINS = {
    "dataset-a/gold/final/FINAL-GOLD-MANIFEST.json": (
        "1957F9E0437E822DFB93B8F9A98B1DEC2EE8DFF179D38C35120DD158DC7838AA"
    ),
    "dataset-a/gold/final/FINAL-GOLD-HASHES.sha256": (
        "19C534F7B6CB348AE4958329989C71DAC1DDDE35DE5C1857C16D22D02E961DDC"
    ),
}

MANIFEST_CONSTANTS = {
    "workload_count": 90,
    "class_counts": {"A": 26, "B": 57, "C": 7, "D": 0},
    "valid_obligation_count": 102,
}

MODEL_SET_TOKENS = [
    "gpt-5.6-sol",
    "gpt-5.6-luna",
    "deepseek-v4-flash",
    "DeepSeek-V4-Flash-0731",
    "HOLD_M3_MODEL_VERSION_CHANGED",
    "reasoning = {\"effort\": \"high\"}",
    "max_output_tokens = 8000",
]

RUN_WINDOW_TOKENS = [
    "2026-08-24T22:15:00Z",
    "2026-09-05T23:59:59Z",
    "NATURALISTIC_MODEL_EVALUATION_00A_RUN_WINDOW_PRE_EXECUTION_REVISION_AUTHORIZED",
]

# Conservative markers that would indicate model-output artifacts in the
# packet tree (none should exist before execution).
OUTPUT_ARTIFACT_MARKERS = [
    "RUN-MANIFEST",
    "run-manifest",
    "response.json",
    "responses.jsonl",
    "model-output",
    "model_output",
]
OUTPUT_ARTIFACT_DIRS = {"runs", "outputs", "responses"}


def is_output_artifact(rel: str) -> bool:
    parts = set(rel.replace("\\", "/").split("/"))
    if parts & OUTPUT_ARTIFACT_DIRS:
        return True
    name = rel.rsplit("/", 1)[-1]
    return any(mk.lower() in name.lower() for mk in OUTPUT_ARTIFACT_MARKERS)


def committed_bytes(rel: str) -> bytes:
    p = subprocess.run(
        ["git", "-C", str(REPO), "show", f"HEAD:{rel}"],
        capture_output=True,
    )
    if p.returncode != 0:
        raise RuntimeError(f"git show HEAD:{rel} failed: {p.stderr.decode()}")
    return p.stdout


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def fail(msg: str) -> None:
    print(f"FAIL: {msg}")
    sys.exit(1)


def main() -> int:
    rel_root = "evidence-gated-task-sufficiency-00"

    # 1. four artifacts
    for rel, pin in FOUR_PINS.items():
        data = committed_bytes(f"{rel_root}/{rel}")
        got = sha256_hex(data)
        if got != pin:
            fail(f"{rel}: committed SHA {got} != pin {pin}")
        print(f"OK  {rel}: {got}")

    # 2. C1-C4 canonical prompts from committed registry bytes
    registry = committed_bytes(f"{rel_root}/PROMPT-REGISTRY.md").decode("utf-8")
    user_template = "Software task:\n\nTITLE:\n{{TITLE}}\n\nBODY:\n{{BODY}}\n"
    for cond in (1, 2, 3, 4):
        m = re.search(
            rf"<!-- CONDITION-{cond}-SYSTEM-BEGIN -->\n(.*?)\n"
            rf"<!-- CONDITION-{cond}-SYSTEM-END -->",
            registry,
            re.S,
        )
        if not m:
            fail(f"condition {cond} marker not found in committed registry")
        canon = (m.group(1) + "\n\n" + user_template).encode("utf-8")
        got = sha256_hex(canon)
        if got != PROMPT_PINS[cond]:
            fail(f"condition {cond} canonical SHA {got} != pin {PROMPT_PINS[cond]}")
        print(f"OK  C{cond} canonical prompt: {got}")

    # 3. Dataset A frozen identities + contents
    for rel, pin in DATASET_A_PINS.items():
        got = sha256_hex(committed_bytes(f"{rel_root}/{rel}"))
        if got != pin:
            fail(f"{rel}: committed SHA {got} != pin {pin}")
        print(f"OK  {rel}: {got}")
    manifest = json.loads(
        committed_bytes(f"{rel_root}/dataset-a/gold/final/FINAL-GOLD-MANIFEST.json")
        .decode("utf-8")
    )
    if manifest.get("workload_count") != MANIFEST_CONSTANTS["workload_count"]:
        fail("workload_count mismatch")
    if manifest.get("class_counts") != MANIFEST_CONSTANTS["class_counts"]:
        fail("class_counts mismatch")
    if manifest.get("valid_obligation_count") != MANIFEST_CONSTANTS["valid_obligation_count"]:
        fail("valid_obligation_count mismatch")
    records = manifest.get("records", [])
    if len(records) != 90 or len({r["workload_id"] for r in records}) != 90:
        fail("records: expected exactly 90 unique workload_ids")
    print("OK  Dataset A contents: n=90, A26/B57/C7/D0, valid obligations=102")

    # 4. planned execution identity
    planned = len(records) * 3 * 4 * 3
    if planned != 3240:
        fail(f"planned runs {planned} != 3240")
    print("OK  planned execution: 90 tasks x 3 models x 4 conditions x 3 runs = 3240")

    # 5. model-set + versioning constants in committed MODEL-MANIFEST
    manifest_text = committed_bytes(f"{rel_root}/MODEL-MANIFEST.md").decode("utf-8")
    for tok in MODEL_SET_TOKENS:
        if tok not in manifest_text:
            fail(f"MODEL-MANIFEST missing token: {tok!r}")
    print("OK  model-set + DeepSeek versioning constants present")

    # 5b. run-window identity in committed MODEL-MANIFEST
    for tok in RUN_WINDOW_TOKENS:
        if tok not in manifest_text:
            fail(f"MODEL-MANIFEST missing run-window token: {tok!r}")
    freeze_text = committed_bytes(
        f"{rel_root}/NATURALISTIC-MODEL-EVALUATION-00A-PRE-RUN-FREEZE.md"
    ).decode("utf-8")
    for tok in RUN_WINDOW_TOKENS:
        if tok not in freeze_text:
            fail(f"freeze record missing run-window token: {tok!r}")
    print(
        "OK  run-window identity: 2026-08-24T22:15:00Z .. "
        "2026-09-05T23:59:59Z (START revised; END unchanged)"
    )

    # 6. no model-output artifacts
    # 6a. committed Git tree scan
    tree = subprocess.run(
        ["git", "-C", str(REPO), "ls-tree", "-r", "--name-only", "HEAD", rel_root],
        capture_output=True,
        text=True,
    )
    if tree.returncode != 0:
        fail("git ls-tree failed")
    committed_offenders = [
        rel
        for rel in tree.stdout.splitlines()
        if is_output_artifact(rel)
    ]
    if committed_offenders:
        fail(f"committed-tree model-output artifacts: {committed_offenders}")
    print("OK  committed-tree scan: no model-output artifacts")

    # 6b. working-tree / untracked filesystem scan
    fs_offenders = []
    for p in PACKET.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(PACKET).as_posix()
        if is_output_artifact(rel):
            fs_offenders.append(rel)
    if fs_offenders:
        fail(f"working-tree model-output artifacts: {fs_offenders}")
    print("OK  working-tree/untracked scan: no model-output artifacts")

    print("\nPRE-RUN-00A-FREEZE-VERIFY=PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
