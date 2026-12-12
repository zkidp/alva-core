#!/usr/bin/env python3
"""Generate an SS2 Mechanical Impact Oracle from a frozen compiler graph snapshot."""

import argparse
import hashlib
import json
from collections import deque
from pathlib import Path

ALLOWED_GRAPH_KINDS = {
    "caller", "signature_dependent", "effect_propagation", "contract_dependent",
    "dependent_module", "type_dependent", "dependency_edge",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value: object) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--compiler-graph-snapshot", type=Path, required=True)
    parser.add_argument("--compiler-binding", type=Path, required=True)
    parser.add_argument("--allowed-input-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--access-log", type=Path, required=True)
    args = parser.parse_args()

    manifest = load(args.allowed_input_manifest)
    if manifest.get("status") != "FROZEN_DENY_BY_DEFAULT" or manifest.get("default") != "DENY":
        raise SystemExit("HOLD_SS2_MIO_INPUT_MANIFEST_NOT_FROZEN_DENY_BY_DEFAULT")
    graph = load(args.compiler_graph_snapshot)
    if graph.get("compiler_binding_sha256") != sha(args.compiler_binding):
        raise SystemExit("HOLD_SS2_MIO_COMPILER_BINDING_MISMATCH")
    if graph.get("program_state_sha256") is None or not graph.get("root_entities"):
        raise SystemExit("HOLD_SS2_MIO_GRAPH_ROOT_OR_PROGRAM_STATE_MISSING")

    adjacency: dict[str, list[dict]] = {}
    for edge in graph.get("edges", []):
        if edge.get("graph_rule") not in ALLOWED_GRAPH_KINDS:
            raise SystemExit("HOLD_SS2_MIO_UNKNOWN_GRAPH_RULE")
        adjacency.setdefault(edge["source_entity"], []).append(edge)
    for edges in adjacency.values():
        edges.sort(key=lambda e: (e["graph_rule"], e["target_entity"], e["location"]))

    queue = deque(sorted(set(graph["root_entities"])))
    visited = set(queue)
    sites = []
    while queue:
        source = queue.popleft()
        for edge in adjacency.get(source, []):
            target = edge["target_entity"]
            evidence_edge = edge["evidence_edge"]
            sites.append({
                "entity": target, "location": edge["location"], "graph_rule": edge["graph_rule"],
                "source_entity": source, "target_entity": target, "evidence_edge": evidence_edge,
                "compiler_evidence_sha256": canonical_sha(evidence_edge),
            })
            if target not in visited:
                visited.add(target)
                queue.append(target)
    sites.sort(key=lambda s: (s["entity"], s["location"], s["graph_rule"], s["source_entity"]))
    access_log = {
        "schema_version": "ss2-mio-access-log-v1",
        "accesses": [
            {"input": "candidate_program_state", "decision": "ALLOW", "sha256": graph["program_state_sha256"]},
            {"input": "frozen_compiler", "decision": "ALLOW", "sha256": sha(args.compiler_binding)},
            {"input": "AIR_program_graph", "decision": "ALLOW", "sha256": sha(args.compiler_graph_snapshot)},
        ],
        "forbidden_access_count": 0,
    }
    args.access_log.write_text(json.dumps(access_log, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    oracle = {
        "schema_version": "ss2-mechanical-impact-oracle-v1", "candidate_id": graph["candidate_id"],
        "compiler_binding_sha256": sha(args.compiler_binding), "program_state_sha256": graph["program_state_sha256"],
        "sites": sites, "access_log_sha256": sha(args.access_log), "independent_of_correctness_artifacts": True,
    }
    args.output.write_text(json.dumps(oracle, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
