#!/usr/bin/env python3
"""Generate and verify the exact V2 operative-protocol resolver."""

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def native(path: str, scope: str = "FULL_ARTIFACT") -> dict:
    value = (ROOT / path).read_bytes()
    return {"path": f"studies/alva-substrate-studies-v2/{path}", "raw_sha256": sha_bytes(value), "operative_scope": scope}


def inherited(study: str, commit: str, path: str, expected: str, scope: str) -> dict:
    value = subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=REPO)
    actual = sha_bytes(value)
    if actual != expected:
        raise SystemExit(f"inherited hash mismatch: {study}:{path}:{actual}")
    return {"repository": "zkidp/alva-research", "commit": commit, "path": path, "raw_sha256": expected, "operative_scope": scope}


ss1 = "ac996a6d7b48e817104ca979e10ad959f87c0ac2"
ss2 = "0b1cefed5e886d873b55268d591c68b384cf4b9b"
ss3 = "f9d43381a1486acd33b9808ec77fdba7a8172ab0"

record = {
    "schema_version": "alva-substrate-studies-v2-operative-resolver-v1",
    "status": "DRAFT_FOR_REVIEW",
    "precedence_high_to_low": [
        "V2_NATIVE_EXPLICIT_RULE",
        "V2_REVIEWER_AMENDMENT_01",
        "INHERITED_EXACT_SCOPED_RULE"
    ],
    "unresolved_or_conflicting_rule": "HOLD_V2_OPERATIVE_PROTOCOL_AMBIGUITY",
    "common_native": [
        native("SOLO-RESEARCHER-CONSTRUCTION-PROTOCOL-V2.md"),
        native("GENERATIVE-BENCHMARK-SPEC-V2.md"),
        native("RANDOMNESS-DERIVATION-SPEC.json"),
        native("INDEPENDENT-ORACLE-QUALIFICATION-SPEC-V2.md"),
        native("COMMON-SUBSTRATE-FREEZE.json"),
        native("V2-REVIEWER-AMENDMENT-01.md")
    ],
    "studies": {
        "SS1_V2": {
            "v2_native": [native("SS1-V2-PREREG.md")],
            "superseded": [
                "multi-human construction and identity gates",
                "change_field-only mutation binding",
                "researcher-selected or locally committed seed"
            ],
            "inherited_exact": [
                inherited("SS1", ss1, "studies/ss1-agent-io-economy/SS1-ENDPOINTS-AND-ESTIMANDS.md", "4e5036370c98ad7b6c7cb7028d3c6dea2d39fea6e97cae6287b5b09a66db9d0e", "co-primary estimands/tests, provider-token definition, missingness and safety; operation binding excluded"),
                inherited("SS1", ss1, "studies/ss1-agent-io-economy/execution-prep/ss1_accounting_adapter.py", "8172f92a931968f2743d24dcaf454ee47881bf26a959e171a9ee9d2aa6520584", "accounting semantics only; implementation must requalify on V2 provider"),
                inherited("SS1", ss1, "studies/ss1-agent-io-economy/SS1-EXECUTION-BUDGET.md", "c1cfc4f31d030ab1ae1c6a7ad19f29264b3e322ddaa589d39a14cc7d96931b61", "session ceilings, incident reserve and fail-closed budget")
            ],
            "explicit_override": "SS1-V2 uses common transactional text mutation and public-entropy-derived scheduling/population seeds."
        },
        "SS2_V2": {
            "v2_native": [native("SS2-V2-PREREG.md")],
            "superseded": ["multi-human construction and identity gates", "researcher-selected or locally committed seed"],
            "inherited_exact": [
                inherited("SS2", ss2, "studies/ss2-semantic-guidance/execution-prep/g1/SS2-G1-FREEZE.json", "b7ba85c717ab44178f5ee7ede57ba9890744dfb6ce350f4ce8c7bf7e7c4b82e1", "G1 implementation evidence subject to common exact-binary gate"),
                inherited("SS2", ss2, "studies/ss2-semantic-guidance/execution-prep/g2/SS2-G2-COMMON-PATH-FREEZE.json", "1b33eda8b73e5bf7d00e38a0b4e7bdcb07b98b7a66d36e34749157bd6479a04b", "candidate-independent common-path evidence"),
                inherited("SS2", ss2, "studies/ss2-semantic-guidance/SS2-TREATMENT-FIDELITY-ADMISSION.md", "6971d0f1dc013fffc856f74798237209fd55c4c8b4b79c9a92d5fceb407c3086", "per-candidate repair-closure fidelity definition"),
                inherited("SS2", ss2, "studies/ss2-semantic-guidance/SS2-ENDPOINTS-AND-ESTIMANDS.md", "5cfcd3268d798b680b135f56ab74fda06b77f569509388bbdc40549359d3acbd", "primary, representation, missingness and safety rules"),
                inherited("SS2", ss2, "studies/ss2-semantic-guidance/SS2-MECHANISM-MEASURES.md", "0f7dc880abd079da05f4a6ac34f4c8ec79844087a6eba9699486cfb0601954c0", "mechanism fields"),
                inherited("SS2", ss2, "studies/ss2-semantic-guidance/SS2-EXECUTION-BUDGET.md", "a815379501565adb118743ea420c8f2ee19633366e05d5f13190852fd5ccf2f2", "session and incident ceilings")
            ],
            "explicit_override": "V2 mechanical construction and independent-oracle qualification replace human provenance; per-candidate fidelity remains mandatory."
        },
        "SS3_V2": {
            "v2_native": [native("SS3-V2-PREREG.md")],
            "superseded": [
                "multi-human author/oracle construction",
                "ambiguous old replicate aggregation wording",
                "researcher-selected or locally committed seed"
            ],
            "inherited_exact": [
                inherited("SS3", ss3, "studies/ss3-transactional-substrate/SS3-RECOVERY-PROTOCOL.md", "2b6f02c153d5affe13b4c18be52c0c6e2ebb0bf654734a0cc0fe04d09d11a400", "R1/R2 recovery sequence and caps"),
                inherited("SS3", ss3, "studies/ss3-transactional-substrate/SS3-ENDPOINTS-AND-DISPOSITIONS.md", "b8a8c515aef8cc627a7532fa05fbb73e49e1002ad64f28616c0d717ae72cedf9", "event flags, terminal precedence, secondary and safety endpoints; old primary aggregation excluded"),
                inherited("SS3", ss3, "studies/ss3-transactional-substrate/SS3-ARM-DIFFERENCE-MANIFEST.md", "c84e2098fbeab3ed87fd884b4b51c6b8a3fc36e807abc4c94517983c2e0c423c", "arm-difference contract except superseded human construction"),
                inherited("SS3", ss3, "studies/ss3-transactional-substrate/SS3-EXECUTION-BUDGET.md", "893a2a21e0944d27b50e7382a2633e1e78bb62d4289b390e74c6b57fd5cbb1f2", "session, response-call, recovery and incident ceilings"),
                inherited("SS3", ss3, "studies/ss3-transactional-substrate/SS3-EVIDENCE-SCHEMA.json", "36381f41f421958bd8beebce8add6cef46c1b7eed62deeaee1b84522c128f290", "event and evidence field vocabulary")
            ],
            "explicit_override": "Session outcome is binary; interleaving score is the mean of two sessions; task-arm score is the mean of three interleaving scores."
        }
    },
    "task_generation": "NOT_AUTHORIZED",
    "model_calls": 0,
    "pilot": "NOT_AUTHORIZED",
    "formal": "NOT_AUTHORIZED"
}

(ROOT / "V2-OPERATIVE-PROTOCOL-RESOLVER.json").write_text(
    json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
)
print(json.dumps({"status": record["status"], "studies": len(record["studies"]), "model_calls": 0}, indent=2))
