#!/usr/bin/env python3
"""Validate internal consistency and authorization boundaries of V2 design."""

import json
import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STUDIES = ROOT.parent
REPO = STUDIES.parent


def load(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    failures = []
    supersession = load("CROSS-STUDY-SUPERSESSION-01.json")
    substrate = load("COMMON-SUBSTRATE-FREEZE.json")
    power = load("POWER-AND-REPRODUCIBILITY-VALIDATION.json")
    randomness = load("RANDOMNESS-DERIVATION-SPEC.json")
    resolver = load("V2-OPERATIVE-PROTOCOL-RESOLVER.json")
    texts = {name: (ROOT / name).read_text(encoding="utf-8") for name in (
        "SOLO-RESEARCHER-CONSTRUCTION-PROTOCOL-V2.md", "GENERATIVE-BENCHMARK-SPEC-V2.md",
        "SS1-V2-PREREG.md", "SS2-V2-PREREG.md", "SS3-V2-PREREG.md")}

    if supersession.get("status") != "DRAFT_FOR_REVIEW" or supersession.get("effective_boundary") != "BEFORE_ANY_SS1_SS2_SS3_CONFIRMATORY_OUTCOME":
        failures.append("prospective_supersession_boundary")
    if substrate.get("status") != "HOLD_PENDING_ONE_BINARY_CROSS_STUDY_QUALIFICATION":
        failures.append("common_binary_hold_missing")
    binaries = substrate.get("existing_binary_evidence", {})
    if binaries.get("byte_identity") is not False or binaries.get("SS2_G1_release_binary_sha256") == binaries.get("SS3_M1_M12_binary_sha256"):
        failures.append("historical_binary_difference_hidden")
    if substrate.get("model_calls") != 0:
        failures.append("substrate_model_calls")
    local_bindings = {
        "compiler_runtime_binding_raw_sha256": STUDIES / "ss2-semantic-guidance/execution-prep/g1/SS2-COMPILER-RUNTIME-BINDING.json",
        "arm_runtime_profiles_raw_sha256": STUDIES / "ss2-semantic-guidance/execution-prep/g1/SS2-ARM-RUNTIME-PROFILES.json",
        "common_transactional_text_path_raw_sha256": STUDIES / "ss2-semantic-guidance/execution-prep/g1/SS2-COMMON-TRANSACTIONAL-TEXT-PATH.json",
        "plain_serializer_schema_raw_sha256": STUDIES / "ss2-semantic-guidance/execution-prep/g1/SS2-PLAIN-SERIALIZER-SCHEMA.json",
        "structured_serializer_schema_raw_sha256": STUDIES / "ss2-semantic-guidance/execution-prep/g1/SS2-STRUCTURED-EQUIVALENT-SERIALIZER-SCHEMA.json",
        "repair_closure_schema_raw_sha256": STUDIES / "ss2-semantic-guidance/execution-prep/g1/SS2-REPAIR-CLOSURE-SCHEMA.json",
        "environment_lock_raw_sha256": STUDIES / "ss2-semantic-guidance/execution-prep/g1/SS2-EXECUTION-ENVIRONMENT-LOCK.json",
    }
    for key, path in local_bindings.items():
        if not path.is_file() or sha(path) != substrate["candidate_artifact_bindings"].get(key):
            failures.append(f"common_substrate_binding:{key}")
    ss3_bytes = subprocess.check_output([
        "git", "show", "f9d43381a1486acd33b9808ec77fdba7a8172ab0:studies/ss3-transactional-substrate/SS3-IMPLEMENTATION-BINDING-03.json"
    ], cwd=REPO)
    if hashlib.sha256(ss3_bytes).hexdigest() != substrate["candidate_artifact_bindings"].get("SS3_implementation_binding_03_raw_sha256"):
        failures.append("common_substrate_binding:SS3_implementation_binding_03_raw_sha256")

    expected = {
        "SS1_V2": (120 * 2 * 3, 16 * 2 * 2, 8 * 25),
        "SS2_V2": (96 * 3 * 3, 16 * 3 * 2, 8 * 22),
        "SS3_V2": (72 * 3 * 2 * 2, 8 * 3 * 2 * 2, 8 * 16),
    }
    for study, (formal, pilot, capacity) in expected.items():
        if power["session_arithmetic"][study]["formal"] != formal or power["session_arithmetic"][study]["pilot"] != pilot:
            failures.append(f"session_arithmetic:{study}")
        if power["candidate_capacity"][study]["total"] != capacity:
            failures.append(f"candidate_capacity:{study}")
    if power.get("model_calls") != 0 or power.get("pilot") != "NOT_AUTHORIZED" or power.get("formal") != "NOT_AUTHORIZED":
        failures.append("execution_boundary")

    entropy = randomness.get("entropy_source", {})
    if not (
        randomness.get("status") == "FROZEN_PROSPECTIVE_EVENT_NOT_YET_OCCURRED"
        and entropy.get("operator") == "NIST"
        and entropy.get("event_time_unix_milliseconds") == 1789430400000
        and entropy.get("retrieval_url") == "https://beacon.nist.gov/beacon/2.0/pulse/time/next/1789430400000"
        and randomness.get("researcher_selected_seed") == "PROHIBITED"
        and randomness.get("pre_event_local_candidate_generation") == "PROHIBITED"
        and randomness.get("fallback_entropy_source") == "NONE_WITHOUT_PROSPECTIVE_REVIEWER_AMENDMENT"
    ):
        failures.append("public_entropy_anti_seed_shopping")

    oracle_text = (ROOT / "INDEPENDENT-ORACLE-QUALIFICATION-SPEC-V2.md").read_text(encoding="utf-8")
    for required in ("separate executables/modules", "must not read the canonical reference tree", "random malformed", "unrelated valid edits", "fault-injection"):
        if required not in oracle_text:
            failures.append(f"independent_oracle_contract:{required}")

    if resolver.get("status") != "DRAFT_FOR_REVIEW" or resolver.get("unresolved_or_conflicting_rule") != "HOLD_V2_OPERATIVE_PROTOCOL_AMBIGUITY":
        failures.append("operative_resolver_status")
    resolver_entries = list(resolver.get("common_native", []))
    for study in resolver.get("studies", {}).values():
        resolver_entries.extend(study.get("v2_native", []))
        resolver_entries.extend(study.get("inherited_exact", []))
    for entry in resolver_entries:
        if entry.get("repository") == "zkidp/alva-research":
            value = subprocess.check_output(["git", "show", f"{entry['commit']}:{entry['path']}"], cwd=REPO)
            actual = hashlib.sha256(value).hexdigest()
        else:
            path = REPO / entry["path"]
            actual = sha(path) if path.is_file() else None
        if actual != entry.get("raw_sha256"):
            failures.append(f"operative_resolver_hash:{entry.get('path')}")
    ss3_text = texts["SS3-V2-PREREG.md"]
    if not all(value in ss3_text for value in ("interleaving score is the arithmetic mean of its two fresh", "mean of all six session outcomes", "{0, 1/6, 2/6, ..., 1}")):
        failures.append("ss3_replicate_aggregation")
    if "compact interface bundle effect" not in texts["SS1-V2-PREREG.md"]:
        failures.append("ss1_bundle_claim_boundary")

    combined = "\n".join(texts.values())
    for required in ("secret seed", "structural oracle", "behavioral oracle", "transactional text", "Mechanical Impact Oracle", "T1", "T2", "T*"):
        if required not in combined:
            failures.append(f"missing_design_contract:{required}")
    if not all("MODEL_EXECUTION_NOT_AUTHORIZED" in texts[name] for name in ("SS1-V2-PREREG.md", "SS2-V2-PREREG.md", "SS3-V2-PREREG.md")):
        failures.append("prereg_authorization_boundary")
    if "never represented as human authors" not in texts["SOLO-RESEARCHER-CONSTRUCTION-PROTOCOL-V2.md"]:
        failures.append("subagent_human_misrepresentation_guard")

    result = {
        "schema_version": "alva-substrate-studies-v2-design-validation-v1",
        "status": "PASS_DESIGN_PACKAGE_READY_FOR_REVIEW" if not failures else "HOLD_V2_DESIGN_PACKAGE_INVALID",
        "checks": 12, "failure_count": len(failures), "failures": failures,
        "common_substrate": substrate["status"], "statistical_requalification": "PENDING",
        "task_generation": "NOT_AUTHORIZED", "model_calls": 0, "pilot": "NOT_AUTHORIZED", "formal": "NOT_AUTHORIZED"
    }
    (ROOT / "SUBSTRATE-STUDIES-V2-DESIGN-VALIDATION-R2.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
