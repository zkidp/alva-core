# 01B-R1 — Package / dependency resolver

## Objective

Resolve a dependency graph to a deterministic version plan, or return a
structured failure. Exercises: graph traversal, constraint intersection,
topological ordering, cycle detection, deterministic tie-breaking.

## Input

```json
{
  "root": { "name": "app", "dependencies": { "a": ">=1.0", "b": "1.2" } },
  "registry": {
    "a": [ { "version": "1.0" }, { "version": "1.1" } ],
    "b": [ { "version": "1.2" } ]
  }
}
```

Package entries in `registry` may themselves carry `dependencies`
(`{ "version": "1.1", "dependencies": { "c": "any" } }`).

## Constraint syntax

```text
"any"      no constraint
"1.2"      exact version
">=1.0"    greater-or-equal (numeric, dotted parts compared left to right)
"<2.0"     strictly less
">=1.0,<2" intersection (comma-separated)
```

Versions are dotted numeric strings compared component-wise
(1.2 < 1.10 in numeric terms: 1,2 vs 1,10).

## Resolution semantics

1. Start from `root.dependencies`; collect every package constraint reachable
   transitively.
2. For each package, the selected version must satisfy ALL constraints from
   every dependent (constraint intersection).
3. Version selection: highest version in `registry` satisfying the
   intersection. Registry order is NOT a tie-break; version order is.
4. If a package has no satisfying version -> `conflict` (report package +
   all contributing constraints).
5. If a package (or any transitive dep) is absent from the registry ->
   `missing`.
6. If dependencies contain a cycle -> `cycle` (report the cycle package
   names, shortest path from root).
7. Output plan order: topological, dependencies before dependents; ties by
   lexicographic package name. `root` itself is not emitted.

## Output

```json
{ "status": "resolved",
  "plan": [ { "name": "c", "version": "1.0" }, { "name": "a", "version": "1.1" } ] }

{ "status": "conflict", "package": "a", "constraints": [ ">=2.0", "<2.0" ] }
{ "status": "missing", "package": "d" }
{ "status": "cycle", "packages": ["a", "b"] }
{ "status": "error", "message": "..." }
```

## Determinism

Same input -> byte-identical output. Version comparison is numeric,
tie-breaks are lexicographic, traversal is deterministic.
