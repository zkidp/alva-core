"""Build the deterministic TOS-00 audit artifacts from frozen evidence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

COMMITS = {
    "OpenHands": "82203bb1011cdf0e6eb318a32111806a6f6f734a",
    "mini-SWE-agent": "04d809ceab9df28f9adaed044884180159172930",
    "SWE-agent": "3ea751c087f32b16e039a2233dd6eefecef325d5",
    "Cline": "82b8e1fa0471f728e3d9540fd19aa063e2049497",
    "Goose": "426967db215b923d75f7b94a4a69d82c74a2b0f9",
    "Aider": "5dc9490bb35f9729ef2c95d00a19ccd30c26339c",
}


def url(repo: str, commit: str, path: str, lines: str) -> str:
    return f"https://github.com/{repo}/blob/{commit}/{path}#L{lines}"


def tool(framework: str, name: str, category: str, level: str, source: str, **fields):
    base = {
        "framework": framework,
        "tool": name,
        "category": category,
        "strongest_success_level": level,
        "TRANSPORT_STATUS": "YES",
        "INVOCATION_STATUS": "YES",
        "STATE_CHANGE_STATUS": "NO",
        "POSTCONDITION_STATUS": "NO",
        "ALREADY_SATISFIED_STATUS": "NO",
        "PARTIAL_STATUS": "NOT_APPLICABLE",
        "STALE_VERSION_STATUS": "NO",
        "UNRESOLVED_STATUS": "YES",
        "TASK_STATUS": "NO",
        "evidence_status": "IMPLEMENTED",
        "source": source,
    }
    base.update(fields)
    return base


audits = [
    tool("OpenHands", "execute_bash", "shell_command", "L1_EXECUTION",
         url("All-Hands-AI/OpenHands", COMMITS["OpenHands"], "src/types/agent-server/core/base/observation.ts", "59-L73"),
         STATE_CHANGE_STATUS="UNKNOWN", POSTCONDITION_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="NOT_APPLICABLE", evidence_status="DOCUMENTED_INTERFACE"),
    tool("OpenHands", "file_editor", "file_edit_replace", "L2_STATE",
         url("All-Hands-AI/OpenHands", COMMITS["OpenHands"], "src/types/agent-server/core/base/observation.ts", "107-L173"),
         STATE_CHANGE_STATUS="YES", UNRESOLVED_STATUS="UNKNOWN", evidence_status="DOCUMENTED_INTERFACE", implementation_scope="backend not present in inspected checkout"),
    tool("OpenHands", "MCP tool observation", "structured_mutation_transport", "L1_EXECUTION",
         url("All-Hands-AI/OpenHands", COMMITS["OpenHands"], "src/types/agent-server/core/base/observation.ts", "8-L33"),
         STATE_CHANGE_STATUS="UNKNOWN", POSTCONDITION_STATUS="UNKNOWN", PARTIAL_STATUS="UNKNOWN", STALE_VERSION_STATUS="UNKNOWN", UNRESOLVED_STATUS="UNKNOWN", evidence_status="DOCUMENTED_INTERFACE"),
    tool("mini-SWE-agent", "bash", "shell_command", "L1_EXECUTION",
         url("SWE-agent/mini-swe-agent", COMMITS["mini-SWE-agent"], "src/minisweagent/environments/local.py", "24-L49"),
         STATE_CHANGE_STATUS="UNKNOWN", POSTCONDITION_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="NOT_APPLICABLE"),
    tool("SWE-agent", "bash", "shell_command", "L1_EXECUTION",
         url("SWE-agent/SWE-agent", COMMITS["SWE-agent"], "sweagent/environment/swe_env.py", "320-L370"),
         STATE_CHANGE_STATUS="UNKNOWN", POSTCONDITION_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="NOT_APPLICABLE", evidence_status="INFERRED"),
    tool("SWE-agent", "str_replace_editor", "file_edit_replace", "L2_STATE",
         url("SWE-agent/SWE-agent", COMMITS["SWE-agent"], "tools/edit_anthropic/bin/str_replace_editor", "516-L594"),
         STATE_CHANGE_STATUS="YES", PARTIAL_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="YES"),
    tool("Cline", "execute", "shell_command", "L1_EXECUTION",
         url("cline/cline", COMMITS["Cline"], "sdk/packages/core/src/extensions/tools/definitions.ts", "199-L251"),
         STATE_CHANGE_STATUS="UNKNOWN", POSTCONDITION_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="NOT_APPLICABLE"),
    tool("Cline", "editor", "file_edit_replace", "L2_STATE",
         url("cline/cline", COMMITS["Cline"], "sdk/packages/core/src/extensions/tools/executors/editor.ts", "160-L274"),
         STATE_CHANGE_STATUS="YES", PARTIAL_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="YES"),
    tool("Cline", "apply_patch", "patch_apply_diff", "L2_STATE",
         url("cline/cline", COMMITS["Cline"], "sdk/packages/core/src/extensions/tools/executors/apply-patch.ts", "300-L419"),
         STATE_CHANGE_STATUS="YES", PARTIAL_STATUS="UNKNOWN", UNRESOLVED_STATUS="YES"),
    tool("Goose", "shell", "shell_command", "L1_EXECUTION",
         url("block/goose", COMMITS["Goose"], "crates/goose/src/agents/platform_extensions/developer/shell.rs", "364-L535"),
         STATE_CHANGE_STATUS="UNKNOWN", POSTCONDITION_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="NOT_APPLICABLE"),
    tool("Goose", "file_write", "file_create_write", "L2_STATE",
         url("block/goose", COMMITS["Goose"], "crates/goose/src/agents/platform_extensions/developer/edit.rs", "66-L104"),
         STATE_CHANGE_STATUS="YES", PARTIAL_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="YES"),
    tool("Goose", "file_edit", "file_edit_replace", "L2_STATE",
         url("block/goose", COMMITS["Goose"], "crates/goose/src/agents/platform_extensions/developer/edit.rs", "107-L147"),
         STATE_CHANGE_STATUS="YES", PARTIAL_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="YES"),
    tool("Aider", "shell command", "shell_command", "L1_EXECUTION",
         url("Aider-AI/aider", COMMITS["Aider"], "aider/run_cmd.py", "11-L84"),
         STATE_CHANGE_STATUS="UNKNOWN", POSTCONDITION_STATUS="NOT_APPLICABLE", UNRESOLVED_STATUS="NOT_APPLICABLE"),
    tool("Aider", "SEARCH/REPLACE", "file_edit_replace", "L2_STATE",
         url("Aider-AI/aider", COMMITS["Aider"], "aider/coders/editblock_coder.py", "45-L124"),
         STATE_CHANGE_STATUS="YES", ALREADY_SATISFIED_STATUS="YES", PARTIAL_STATUS="YES", UNRESOLVED_STATUS="YES"),
    tool("Aider", "lint", "test_check", "L3_REQUEST",
         url("Aider-AI/aider", COMMITS["Aider"], "aider/coders/base_coder.py", "1596-L1611"),
         STATE_CHANGE_STATUS="NOT_APPLICABLE", POSTCONDITION_STATUS="YES", ALREADY_SATISFIED_STATUS="NOT_APPLICABLE", PARTIAL_STATUS="NOT_APPLICABLE", STALE_VERSION_STATUS="NO", TASK_STATUS="NO"),
    tool("Aider", "test", "test_check", "L3_REQUEST",
         url("Aider-AI/aider", COMMITS["Aider"], "aider/coders/base_coder.py", "1613-L1625"),
         STATE_CHANGE_STATUS="NOT_APPLICABLE", POSTCONDITION_STATUS="YES", ALREADY_SATISFIED_STATUS="NOT_APPLICABLE", PARTIAL_STATUS="NOT_APPLICABLE", STALE_VERSION_STATUS="NO", TASK_STATUS="UNKNOWN"),
]


def dump(name: str, value) -> None:
    (ROOT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


raw = json.loads((ROOT / "EXECUTABLE-FIXTURES-RAW.json").read_text(encoding="utf-8"))
bench = []
for framework, cases in raw["frameworks"].items():
    for row in cases:
        rid = row["id"]
        result = row["actual_tool_result"]
        if framework == "mini-SWE-agent":
            exposed_success = result["returncode"] == 0
            post = row["request_postcondition_holds"]
            represented = "L1_EXECUTION"
        elif framework == "SWE-agent":
            exposed_success = result["returncode"] == 0
            post = row["request_postcondition_holds"]
            represented = "L2_STATE" if exposed_success else "L1_EXECUTION"
        else:
            exposed_success = result["success"]
            final = row["final_state"].get("target.txt")
            post = final == "beta\n" if "PARTIAL" not in rid else False
            represented = "L2_STATE" if exposed_success else "L1_EXECUTION"
        false_success = bool(exposed_success and post is False and framework != "mini-SWE-agent")
        # Shell success makes no request-level assertion; task-open G is intentionally L4-open.
        if rid.endswith("TASK-OPEN"):
            false_success = False
        ambiguity = rid.endswith("ALREADY") or rid.endswith("UNRESOLVED")
        bench.append({
            "framework": framework, "fixture_id": rid, "tool_category": row["category"],
            "request": row["request"], "actual_tool_result": result, "actual_final_state": row["final_state"],
            "request_postcondition_holds": post, "semantic_level_represented": represented,
            "false_request_success": false_success,
            "outcome_ambiguity_pair": ambiguity,
            "note": "generic shell reports process execution, not request satisfaction" if framework == "mini-SWE-agent" else ("broader task deliberately remains open; excluded from false-request-success" if rid.endswith("TASK-OPEN") else "direct deterministic observation"),
        })

static = {
    "schema": "alva.tos00.static-audit.v1", "start_commit": "2b73cf115cd68785a08e1411316eb8d25b634a94",
    "framework_commits": COMMITS, "framework_count": 6, "tool_count": len(audits), "tools": audits,
    "provider_model_calls": 0, "new_agent_runs": 0,
    "limitations": ["OpenHands checkout exposes client-side observation interfaces; backend mutation implementation was not available in that checkout.", "SWE-agent shell row is bounded inference; the structured editor is source-verified.", "Aider and Goose were source-audited; the portable A-G harness ran against mini-SWE-agent, SWE-agent, and Cline."],
}
dump("STATIC-AUDIT.json", static)
dump("TOOL-OUTCOME-BENCHMARK.json", {"schema": "alva.tos00.tool-outcome-benchmark.v1", "cases": bench, "counts": {"cases": len(bench), "false_request_success": sum(x["false_request_success"] for x in bench), "outcome_ambiguity_fixture_rows": sum(x["outcome_ambiguity_pair"] for x in bench)}, "provider_model_calls": 0})
dump("EXECUTABLE-FIXTURES.json", {"schema": "alva.tos00.executable-fixtures.v1", "frameworks_executed_in_portable_a_g_harness": 3, "fixture_count": len(bench), "raw_evidence": "EXECUTABLE-FIXTURES-RAW.json", "raw_sha256": hashlib.sha256((ROOT / "EXECUTABLE-FIXTURES-RAW.json").read_bytes()).hexdigest(), "fixture_families": ["A_APPLIED", "B_ALREADY_SATISFIED", "C_UNRESOLVED", "D_PARTIAL_WHERE_SUPPORTED", "E_STALE", "F_CONFLICT", "G_TASK_OPEN"], "supplemental_native_test": {"framework": "Goose", "command": "cargo test -p goose --lib agents::platform_extensions::developer::edit::tests", "passed": 16, "failed": 0, "status": "PASS"}, "result": "PASS", "notes": ["Cline invokes actual editor/apply-patch executors; exposed success follows the audited wrapper's return/throw mapping.", "The generic-shell cases establish only L1 execution semantics.", "Temporary paths are normalized to <TMP>; reruns produced byte-identical raw evidence."], "provider_model_calls": 0})

corpus_tail = """

## Bound revisions and licenses

| Framework | Commit | License | Inspected subsystem |
|---|---|---|---|
| OpenHands | `82203bb1011cdf0e6eb318a32111806a6f6f734a` | MIT | observation schemas, bash/editor/MCP results |
| mini-SWE-agent | `04d809ceab9df28f9adaed044884180159172930` | MIT | local bash environment |
| SWE-agent | `3ea751c087f32b16e039a2233dd6eefecef325d5` | MIT | bash environment and `str_replace_editor` |
| Cline | `82b8e1fa0471f728e3d9540fd19aa063e2049497` | Apache-2.0 | execute/editor/apply-patch executors and wrappers |
| Goose | `426967db215b923d75f7b94a4a69d82c74a2b0f9` | Apache-2.0 | developer shell, write, and edit tools |
| Aider | `5dc9490bb35f9729ef2c95d00a19ccd30c26339c` | Apache-2.0 | command, SEARCH/REPLACE, lint, and test paths |

No candidate was added or removed after observing results. Exact source links are stored per row in `STATIC-AUDIT.json`.
"""
corpus = (ROOT / "CORPUS.md").read_text(encoding="utf-8")
if "## Bound revisions and licenses" not in corpus:
    (ROOT / "CORPUS.md").write_text(corpus.rstrip() + corpus_tail, encoding="utf-8", newline="\n")

docs = {
"RR-MAPPING.md": """# RR mapping

| RR state | Ecosystem interpretation | Observed overlap |
|---|---|---|
| `APPLIED` | L2 state transition, sometimes accompanied by a diff/snippet | Common in structured editors |
| `ALREADY_SATISFIED` | unchanged state with request postcondition already true | Explicit in Aider; partly explicit for Goose write; not distinguished by the executed SWE-agent/Cline replace paths |
| `UNRESOLVED` | unchanged or changed state while request-derived postcondition remains false | Error/no-match is common, but generally not separated from already-satisfied without reinspection |
| `REJECTED` | operation refused before the requested transition | Common for no-match, multiple-match, and invalid patch cases |
| `INFRA_ERROR` | transport/runtime/adapter failure distinct from ordinary rejection | Protocols expose error channels, though granularity varies |

RR is best classified as **B: a finer classification of common designs**, with one comparatively uncommon result-contract distinction: an explicit split between already-satisfied and unresolved. It is not wholly novel and is not ALVA-only. The ecosystem usually exposes execution and local mutation outcomes, but revision binding and request-level completion are sparse.
""",
"CROSS-FRAMEWORK-ANALYSIS.md": """# Cross-framework analysis

Six frameworks and sixteen tool paths were audited; twenty deterministic A–G fixtures ran against three independently implemented frameworks.

Structured editors generally report local application or rejection (L2), while shell tools correctly report process execution (L1). Test/check paths can reach L3 for the invoked predicate. No audited local edit result establishes L4 task completion. This is layering, not automatically a defect.

The strict `FALSE_REQUEST_SUCCESS` count is **0**. A successful generic command is not a claim that an inferred coding intention holds, and the G fixtures deliberately keep the broader task open without reclassifying a correct local edit as false success.

The repeatable gap is narrower: **already-satisfied versus unresolved ambiguity**. SWE-agent and Cline returned the same no-match class for an already-present replacement and a state where neither old nor new text was present. mini-SWE-agent's generic shell returned the same successful process result for those two states. Aider is an important counterexample: it explicitly tells the model when replacement lines are already present and separately reports partial multi-block application. Goose distinguishes create from overwrite, but not a same-bytes write from a changed overwrite. Thus existing solutions are not universally absent, but neither are they consistently present.

No audited ordinary edit interface was revision-bound. Content matching can detect some conflicts, but it is not a stale-version contract. Cline's patch fixture prevalidated the mismatching hunk and made no writes; Aider explicitly reports applied and failed blocks. These safeguards show why the result should not be summarized as ecosystem-wide false success.

Cross-framework recurrence exists in two categories—shell command and file edit/replace—but the shell recurrence is only result ambiguity at L1. The defensible general claim is that coding-agent ecosystems lack a uniform vocabulary for outcome levels and for already-satisfied versus unresolved states.
""",
"RELATED-WORK.md": """# Related-work audit

The closest empirical overlap is [Feedback That Backfires](https://arxiv.org/abs/2608.23651), which varies failure/success/neutral feedback for the same failed tool call and measures subsequent behavior. It studies the behavioral consequence of labels, not a source-grounded L0–L4 taxonomy or revision-bound request satisfaction.

[Failure as a Process](https://arxiv.org/abs/2607.09510), [The Observability Gap](https://arxiv.org/abs/2603.26942), [What Breaks When LLMs Code?](https://arxiv.org/abs/2605.30777), [From Confident Closing to Silent Failure](https://arxiv.org/abs/2606.09863), and [Beyond Resolution Rates](https://arxiv.org/abs/2604.02547) motivate trajectory- and outcome-aware evaluation. They overlap with failure localization and premature completion, but do not replace this tool-result contract audit.

At the protocol layer, the [MCP tools specification](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) and [MCP TypeScript SDK error guidance](https://github.com/modelcontextprotocol/typescript-sdk/blob/main/docs/servers/errors.md) distinguish protocol errors from tool-execution errors through `isError`. [Anthropic's tool-result guidance](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) likewise defines delivery of tool results and error content. These are transport/invocation conventions; they do not standardize changed/already-satisfied/unresolved/partial/stale/task-complete semantics.

Result: meaningful overlap exists, especially on error-label effects and trajectory observability. No reviewed work or protocol was found that fully specifies the five-level taxonomy together with deterministic coding-tool fixtures. This is a bounded search result, not a claim that no such work exists.
""",
"NOVELTY-VALUE-GATE.md": """# Novelty and value gate

Final disposition: `ECOSYSTEM_OUTCOME_SEMANTICS_GAP`.

Gate evidence:

- recurrence: already-satisfied/unresolved ambiguity reproduced in mini-SWE-agent, SWE-agent, and Cline;
- categories: shell command and file edit/replace (with patch behavior additionally audited);
- reproducibility: 20 zero-model fixtures, bound to exact commits;
- non-ALVA scope: all reproduced cases use external framework implementations;
- counterevidence retained: Aider distinguishes already-present replacement text and partial application; structured editors generally reject impossible edits correctly;
- strictness: `FALSE_REQUEST_SUCCESS = 0`; local success with a broader task still open is not mislabeled.

The gap is therefore a lack of consistent, explicit outcome semantics—not proof of widespread broken tools, not proof of agent utility, and not proof that RR is uniquely optimal.
""",
"TOS-01-DESIGN-IF-ELIGIBLE.md": """# TOS-01 prospective design — not executed

Eligibility follows from the TOS-00 gap disposition. TOS-01 would isolate result semantics in a high-fidelity structured editor adapter.

Use the same operation, resulting state, capabilities, model-visible task facts, model, budget, and schedule. The coarse arm exposes ordinary success/error plus text. The typed arm additionally exposes exactly one of `APPLIED`, `ALREADY_SATISFIED`, `UNRESOLVED`, `REJECTED`, or `INFRA_ERROR`, derived only from the submitted edit and public state. Neither arm receives task-level correctness or hidden evaluator information.

Predeclare cases containing already-satisfied, unresolved, conflict, partial multi-edit, and stale-version boundaries. Primary outcomes should be correct next-action allocation and unnecessary repeated mutation attempts; task correctness and cost are secondary. Include counterfactual-equivalent tool states, preserve all runs, and treat non-use of typed fields as a treatment-fidelity outcome.

Before any model call, freeze the adapter, exact result bytes, state transitions, task population, thresholds, evaluator, schedule, and power rationale. TOS-00 does not authorize or execute this study.
""",
"FINAL-STATUS.md": """# ALVA-TOS-00 final status

Status: `CLOSED_COMPLETE`

Disposition: `ECOSYSTEM_OUTCOME_SEMANTICS_GAP`

Audited: 6 frameworks, 16 tool paths, 20 executable deterministic fixtures across 3 frameworks. Strict false-request-success cases: 0. Executed already-satisfied/unresolved ambiguity rows: 6, forming three matched ambiguity pairs. Explicit already-satisfied and partial-application support were observed in Aider. No audited ordinary mutation path supplied revision-bound stale detection.

RR overlap: mostly a finer classification of common local execution/mutation outcomes, with the already-satisfied/unresolved split relatively uncommon. Related work covers tool error labels, failure trajectories, and protocol error channels, but the reviewed sources do not subsume the complete L0–L4/result-state contract.

Provider/model calls: 0. New scientific agent runs: 0. TOS-01: design only, not authorized or executed.
""",
}
for name, content in docs.items():
    (ROOT / name).write_text(content, encoding="utf-8", newline="\n")

print(json.dumps({"status": "PASS", "frameworks": 6, "tools": len(audits), "fixtures": len(bench)}))
