"""Deterministic failure-grounded repair-slice derivation."""
from __future__ import annotations
import ast, hashlib, json
from pathlib import Path


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha(value):
    return hashlib.sha256(value if isinstance(value, bytes) else canonical(value)).hexdigest()


def source_index(root: Path):
    entities={}; edges=[]
    for path in sorted(root.glob("*.py")):
        tree=ast.parse(path.read_text(encoding="utf-8"), filename=path.name)
        imports={}
        for node in tree.body:
            if isinstance(node,ast.ImportFrom) and node.module:
                for alias in node.names: imports[alias.asname or alias.name]=f"{node.module}.{alias.name}"
        for node in tree.body:
            if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):continue
            name=f"{path.stem}.{node.name}";args=[x.arg for x in node.args.args]
            entities[name]={"canonical_name":name,"kind":"function","module":path.stem,"path":path.name,"line":node.lineno,"end_line":getattr(node,"end_lineno",node.lineno),"signature":f"{node.name}({', '.join(args)})"}
            for child in ast.walk(node):
                if isinstance(child,ast.Call):
                    called=None
                    if isinstance(child.func,ast.Name):called=imports.get(child.func.id,f"{path.stem}.{child.func.id}")
                    elif isinstance(child.func,ast.Attribute) and isinstance(child.func.value,ast.Name):called=f"{child.func.value.id}.{child.func.attr}"
                    if called:edges.append({"from":name,"to":called,"fact":"direct source call"})
    return entities,sorted(edges,key=lambda x:(x["from"],x["to"]))


def derive(root: Path, revision: str, public_result: dict, task_contract: str):
    failed=[x for x in public_result.get("events",[]) if x.get("status")!="PASS"]
    if not failed:raise ValueError("PUBLIC_FAILURE_REQUIRED")
    entities,edges=source_index(root); implicated=[]
    for event in failed:
        entry=event.get("entrypoint")
        if entry in entities and entry not in implicated:implicated.append(entry)
    callers=sorted({e["from"] for e in edges if e["to"] in implicated})
    callees=sorted({e["to"] for e in edges if e["from"] in implicated and e["to"] in entities})
    related=sorted(set(implicated+callers+callees))
    locations=[{k:entities[n][k] for k in ["canonical_name","path","line","end_line","signature"]} for n in related]
    flow=[e for e in edges if e["from"] in related or e["to"] in related]
    first=failed[0]
    result={
        "revision":revision,
        "failure":{"kind":first.get("failure_code"),"public_check_or_test":first.get("probe_id"),"public_input":first.get("public_input"),"observed":first.get("actual"),"expected_public_relation":first.get("expected_relation")},
        "localization":{"directly_implicated_entities":implicated,"relevant_source_locations":locations,"relevant_callers":callers,"relevant_callees":callees},
        "flow":flow,
        "preserved_constraints":[f"Public task contract SHA256 is {hashlib.sha256(task_contract.encode()).hexdigest()}.","Source files remain authoritative and edits require the current revision."],
        "unknowns":["Behavior outside the public failure and source-visible relations was not established."],
    }
    if not locations:result["unknowns"].append("No failing entrypoint matched a top-level source declaration.")
    return result


def semantic_facts(slice_obj):
    facts=[]
    def add(kind,key,value):facts.append({"kind":kind,"key":key,"value":value})
    add("revision","revision",slice_obj["revision"])
    for key,value in sorted(slice_obj["failure"].items()):add("failure",key,value)
    for key in ["directly_implicated_entities","relevant_callers","relevant_callees"]:
        for value in slice_obj["localization"][key]:add("localization",key,value)
    for value in slice_obj["localization"]["relevant_source_locations"]:add("localization","source_location",value)
    for value in slice_obj["flow"]:add("flow","edge",value)
    for value in slice_obj["preserved_constraints"]:add("constraint","preserved",value)
    for value in slice_obj["unknowns"]:add("unknown","unknown",value)
    return sorted(facts,key=lambda x:canonical(x))


def render_facts_text(facts):
    lines=["FAILURE-GROUNDED REPAIR FACTS (neutral text; no patch is suggested):"]
    for fact in facts:lines.append(f"- {fact['kind']} | {fact['key']} | {json.dumps(fact['value'],sort_keys=True,ensure_ascii=False)}")
    return "\n".join(lines)+"\n"


def render_structured(slice_obj, fact_hash):
    return "FAILURE_GROUNDED_REPAIR_SLICE (machine-derived facts; no patch is suggested):\n"+json.dumps({"semantic_fact_sha256":fact_hash,"slice":slice_obj},sort_keys=True,ensure_ascii=False,indent=2)+"\n"
