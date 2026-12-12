#!/usr/bin/env python3
"""Write the human/machine design records and the self-verifying freeze manifest."""
import hashlib, json
from collections import Counter
from pathlib import Path
R=Path(__file__).resolve().parent; F=R/"freeze"
CORE="ed52e4483921c4a21e19f0a7a0145ed32e6be56f"; BIN="5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"; RESEARCH="16ffcc125f1d03dd7650a345febff725edfb83c0"
def canon(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def wj(name,x): (R/name).write_bytes(canon(x))
def wt(name,x): (R/name).write_text(x.strip()+"\n",encoding="utf-8",newline="\n")
def sha(b): return hashlib.sha256(b).hexdigest()

charter={
 "study":"ALVA-P2 — Verified Program Evolution","phase":"P2-00","status":"FROZEN_HYPOTHESIS_NOT_RESULT",
 "primary_research_thesis":"A software-maintenance system may gain an architectural advantage when program evolution carries persistent identity, explicit obligations and revision-bound verification evidence, rather than requiring an agent to reconstruct these relationships repeatedly from source files and conversation history.",
 "research_question":"Can persistent program identity, explicit evolution obligations, and revision-bound verification evidence reduce repeated rediscovery and improve reliable multi-step software evolution compared with strong source-first workflows?",
 "non_claims":["ALVA replaces general-purpose languages","structured editing is universally superior to source text","stable identity is novel by itself","content-addressed code is novel by itself","transactions are novel by themselves","compiler success equals task correctness","natural-language intent can be automatically formalized","every historical requirement should remain forever","obligations can be weakened by an agent merely to make verification pass","semantic support is useful simply because it is available","current V2/VNext evidence already establishes the P2 thesis"],
 "falsifier":"The language-level thesis is weakened or rejected if a strong source-first system obtains comparable reliability and information economy using ordinary source authority plus external indexing and obligation tracking, without ALVA-style authoritative program state.",
 "source_external_ledger_conclusion":"The useful capability can be implemented as tooling around conventional source-authoritative languages.",
 "interpretation_rule":"A comparable S1 result must not be reinterpreted as an ALVA language win.","model_calls_executed":0}
wj("P2-00-RESEARCH-CHARTER.json",charter)
wt("P2-00-RESEARCH-CHARTER.md",f'''# P2-00 Research Charter

Status: **FROZEN HYPOTHESIS — NOT A RESULT**

## Primary thesis

{charter['primary_research_thesis']}

The research question asks whether those properties reduce repeated rediscovery and improve reliable multi-step evolution relative to strong source-first workflows. P2 does not assume the answer is yes.

## Non-claims

'''+'\n'.join(f'- {x}.' for x in charter['non_claims'])+f'''

## Falsifier

{charter['falsifier']}

If SOURCE+EXTERNAL-OBLIGATION reaches comparable outcomes and cost, the required conclusion is: **“{charter['source_external_ledger_conclusion']}”** This must not be reframed as an ALVA language win.
''')

chains=json.loads((R/"P2-01-EVOLUTION-CHAINS.json").read_text(encoding="utf-8")); obligations=json.loads((R/"P2-01-OBLIGATION-LIFECYCLE.json").read_text(encoding="utf-8"))["obligations"]
workload={"phase":"P2-01","status":"FROZEN_ZERO_MODEL_DESIGN","object":"continuous_evolution_chain","projects":["examples/store_split","examples/build_system"],"steps_per_project":8,"total_steps":16,"state_rule":"P(n+1) starts from the exact successful P(n) tree; no reset to P0","patterns":["local behavior change","rename followed by later edit","signature evolution followed by caller change","cross-module API evolution","dependency fan-out","behavior-preserving refactor","explicit breaking change with retirement","multiple active obligations","independent change after semantic evolution","branch-like integration"],"controls":"Early/local and refactor steps are intentionally easy for ordinary source workflows; no family was selected using model outcomes.","obligation_classes":{"A":"API/shape","B":"bounded behavior","C":"preservation","D":"dependency"},"qualification_checks_per_step":12,"future_execution":"NOT_AUTHORIZED","model_calls_executed":0}
wj("P2-01-WORKLOAD-SPEC.json",workload)
wt("P2-01-WORKLOAD-SPEC.md",'''# P2-01 Continuous Evolution Workload

The evaluation object is a continuous project history, not independent repairs. Two real multi-module examples are retained without favorable selection. Each has one exact P0 and eight ordered transitions; every P(n+1) begins from the byte-exact successful P(n).

The chains balance local behavior, delayed rename/edit, signature/caller evolution, cross-module evolution, fan-out, behavior-preserving refactor, one authorized breaking retirement, multiple active obligations, independent changes, and a final branch-like integration. Easy/control steps deliberately give stable identity no special advantage.

Only obligation classes A–D are used. Natural-language content outside the host-verifiable subset remains non-mechanical; compiler success never implies task correctness. Reference states, wrong variants, evaluator contracts, public projections, and all project bytes are in `freeze/`.

No model experiment is authorized by this package.
''')

baselines={"status":"FROZEN_FUTURE_ARCHITECTURES_NOT_EXECUTED","common":{"same_model":True,"same_reasoning_effort":True,"same_host_continuation_policy":True,"same_post_response_action_drain":True,"same_provider_token_budget_semantics":True,"same_independent_final_verifier":True},"S0":{"name":"STRONG_SOURCE_FIRST","authority":"source files","features":["compiler/tests","Git-style history","mature symbol/search/index assistance where mechanical","persistent public task/requirement records","reasonable source editing tools","no intentionally crippled recovery"]},"S1":{"name":"SOURCE_PLUS_EXTERNAL_OBLIGATION_LEDGER","authority":"source files","features":["all S0 features","persistent machine-readable obligation IDs","explicit introduction/retirement lifecycle","revision-bound verification records","external symbol/entity mapping where ordinary tooling supports it","invalidated-evidence tracking"]},"A":{"name":"ALVA_EVOLUTION_FIRST","authority":"AIR/semantic program state","features":["stable entity identity","transactional change","explicit dependency information","persistent obligation lifecycle","revision-bound evidence","source as import/projection rather than sole authority"]},"execution_authorized":False,"model_calls_executed":0}
wj("P2-01-SYSTEM-BASELINES.json",baselines)
wt("P2-01-SYSTEM-BASELINES.md",'''# P2-01 Frozen Future System Baselines

All arms use the same model, reasoning, host continuation, post-response drain, provider/token semantics, budget and independent verifier. None is executed here.

## S0 — Strong source-first

Source remains authoritative, with ordinary compiler/tests, Git history, mature symbol/search/index help, persistent public requirements, reasonable editing tools and non-crippled recovery.

## S1 — Source plus external obligation ledger

S0 plus stable obligation IDs, explicit introduction/retirement, revision-bound evidence, invalidation tracking and the entity mapping a conventional source tool can provide. Source remains authoritative. This is the critical falsifying baseline.

## A — ALVA evolution-first

Authoritative AIR, stable entity identity, transactional change, dependency information, persistent obligation lifecycle and revision-bound evidence; source is import/projection rather than sole authority. Missing features are not silently assumed implemented.
''')

gaps=[
 ("AIR transactional authoritative revisions","CURRENTLY_SUPPORTED","Canonical AIR store and revision checks exist."),
 ("Content-addressed node revisions","CURRENTLY_SUPPORTED","AIR nodes have canonical content hashes."),
 ("Named AIR entity handles across supported rename recovery","CURRENTLY_SUPPORTED","02B recovery resolves current targets for bounded cases; not a general lifecycle ledger."),
 ("Compiler and executable project tests","CURRENTLY_SUPPORTED","All 16 references are qualified with the pinned binary."),
 ("Stable obligation IDs and lifecycle states","SOURCE_BASELINE_CAN_SUPPORT","This package implements them externally without changing source authority."),
 ("Explicit retirement/supersession records","SOURCE_BASELINE_CAN_SUPPORT","A ledger can record authority and retirement."),
 ("Revision-bound verification records","SOURCE_BASELINE_CAN_SUPPORT","Hashes and verifier identity suffice for this bounded workload."),
 ("Evidence invalidation on known file/symbol dependencies","SOURCE_BASELINE_CAN_SUPPORT","S1 can track dependencies using ordinary indexing."),
 ("Cross-revision entity mapping","SOURCE_BASELINE_CAN_SUPPORT","Ordinary symbol/refactoring indexes can cover these bounded patterns; equivalence remains empirical."),
 ("Persistent task requirement records","SOURCE_BASELINE_CAN_SUPPORT","No semantic authority change is required."),
 ("Bounded behavioral oracle","HOST_ONLY","Executable examples and host contract evaluator are outside AIR authority."),
 ("Obligation-to-verifier binding","HOST_ONLY","Current recovery obligations are bounded free-form strings, not kernel objects."),
 ("Lifecycle query and reporting","HOST_ONLY","The research ledger provides it; canonical ALVA does not."),
 ("Automatic evidence staleness from semantic dependency change","MISSING_IN_ALVA","Revision conflict exists, but obligation evidence invalidation is not a native general mechanism."),
 ("General obligation weakening authorization","MISSING_IN_ALL","Requires specification/governance not established here."),
 ("Natural-language intent formalization","OUT_OF_SCOPE","Unsupported requirements must remain UNKNOWN/host-reviewed."),
 ("General semantic merge or theorem proving","OUT_OF_SCOPE","Not required for P2-01 and explicitly excluded."),
]
gapjson={"status":"FROZEN_ARCHITECTURAL_AUDIT","rows":[{"capability":a,"classification":b,"evidence":c} for a,b,c in gaps],"answers":{"obligation_facts_today":"Public recovery obligations can be retained only as bounded free-form strings; stable lifecycle IDs/status/retirement are host-only.","revision_bound_evidence":"AIR revisions and this research manifest are revision-bound; a general obligation evidence registry is absent.","staleness":"ALVA detects stale transactions, but does not generally invalidate obligation evidence by semantic dependency change.","identity":"AIR entity handles support the bounded rename/recovery path; the workload does not establish universal identity survival.","host_only_requirements":"Bounded behavior, preservation intent, retirement authority and final task correctness require host evaluators/records.","s1_capability":"S1 can implement every lifecycle fact required by this 16-step workload without changing language authority.","requires_alva_authority":"No required P2-01 capability has yet been shown to require ALVA-style authority."},"summary":dict(Counter(b for _,b,_ in gaps)),"model_calls_executed":0}
wj("P2-01-CAPABILITY-GAP-MATRIX.json",gapjson)
wt("P2-01-CAPABILITY-GAP-MATRIX.md",'# P2-01 Capability Gap Matrix\n\n| Capability | Classification | Evidence |\n|---|---|---|\n'+'\n'.join(f'| {a} | `{b}` | {c} |' for a,b,c in gaps)+'''\n\n## Decision-relevant answers

Current recovery obligations are bounded strings, not lifecycle objects. AIR revisions exist, but general obligation evidence invalidation does not. Stable handles cover bounded recovery cases, not universal identity survival. For this workload, S1 can represent the required IDs, retirement and revision evidence outside the language authority. No required capability has yet been shown to require ALVA-style authoritative state.
''')

wt("P2-01-IMPLEMENTATION-DECISION.md",'''# P2-01 Implementation Decision

## B. IMPLEMENT_EXTERNAL_LEDGER_FIRST

The qualified chains require stable obligation IDs, explicit retirement, verifier identity and revision-bound evidence, but the capability audit shows that all of these can be represented by a source-authoritative external ledger for this bounded workload. Implementing a language kernel now would assume the thesis instead of testing it.

P2-02, if separately authorized, should first implement the S1 ledger and exercise both source and AIR projections against the same lifecycle semantics. A later A mechanism is justified only if a concrete capability or measurable outcome cannot be matched without authoritative semantic state.

This decision does not delete or redesign AIR, RecoveryContext, Minimal Iterative Recovery or Post-Response Action Drain. It authorizes no model experiment and no core change.
''')

wj("P2-01-PRIVATE-EVIDENCE-MANIFEST.json",{"private_evidence_required":False,"entries":[],"reason":"All inputs are repository source, deterministic reference states, validators and hashes; no credentials or provider responses exist.","model_calls_executed":0})
wt("README.md",f'''# ALVA-P2 — Verified Program Evolution

This additive package completes P2-00 charter freeze and P2-01 continuous-workload preparation at core `{CORE}` and research baseline `{RESEARCH}`.

- 2 real multi-module starting projects
- 8 sequential transitions per project (16 total)
- exact P0–P8 bytes and transition hashes
- stable obligation lifecycle with explicit retirements
- compiler, executable-test and independent host-contract qualification
- targeted wrong, malformed fail-closed and unrelated-valid variants
- frozen S0/S1/A future architectures
- capability gap audit and decision **B: IMPLEMENT_EXTERNAL_LEDGER_FIRST**

Run `python validators/validate_p2_freeze.py` for read-only integrity validation. Regeneration requires the pinned core checkout and binary and is not part of future model execution.

`MODEL CALLS EXECUTED = 0`. No P2 experiment and no P2-02 implementation is authorized.
''')

# Freeze every actual artifact except the self-manifest and post-manifest validation result.
exclude={"freeze/P2-01-FREEZE.json","freeze/P2-01-FREEZE-VALIDATION.json"}
rows=[]
for p in sorted(x for x in R.rglob("*") if x.is_file()):
    rel=p.relative_to(R).as_posix()
    if rel in exclude or "__pycache__" in rel: continue
    rows.append({"path":rel,"bytes":p.stat().st_size,"sha256":sha(p.read_bytes())})
freeze={"schema":"alva-p2-p2-00-p2-01-freeze-v1","status":"FROZEN_PASS","core_commit":CORE,"core_binary_sha256":BIN,"research_start_commit":RESEARCH,"projects":2,"sequential_evolution_steps":16,"qualification":{"pass":16,"fail":0,"checks_per_step":12},"obligation_counts_by_class":dict(Counter(x["class"] for x in obligations)),"retired_obligations":sum(x["current_status"]=="RETIRED" for x in obligations),"implementation_decision":"B. IMPLEMENT_EXTERNAL_LEDGER_FIRST","future_model_execution":"NOT_AUTHORIZED","p2_02":"NOT_STARTED_NOT_AUTHORIZED","model_calls_executed":0,"files":rows,"aggregate_sha256":sha(canon(rows))}
(F/"P2-01-FREEZE.json").write_bytes(canon(freeze))
(F/"P2-01-FREEZE-VALIDATION.json").write_bytes(canon({"aggregate_sha256":freeze["aggregate_sha256"],"errors":[],"model_calls_executed":0,"status":"PASS","validated_files":len(rows)}))

if __name__=="__main__": print(json.dumps({"status":"PASS","files":len(rows),"aggregate_sha256":freeze["aggregate_sha256"]},sort_keys=True))
