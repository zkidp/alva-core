// 01C R1 resolver — TypeScript reference implementation.
//
// Contract identical to the frozen Alva implementation: deterministic
// sorted traversal; highest satisfying version; dependency closure = union
// of dependencies of every satisfying version; missing/conflict/cycle;
// topological plan with lexicographic ties; root excluded.
//
// Resolver result uses a discriminated union (idiomatic TS for variants).

import * as fs from "fs";

type Entry = { version: string; dependencies?: Record<string, string> };
type Registry = Record<string, Entry[]>;
type Input = { root: { name: string; dependencies: Record<string, string> }; registry: Registry };

type PlanEntry = { name: string; version: string };
type ResolveResult =
  | { status: "resolved"; plan: PlanEntry[] }
  | { status: "conflict"; package: string; constraints: string[] }
  | { status: "missing"; package: string }
  | { status: "cycle"; packages: string[] }
  | { status: "error"; message: string };

type Case = { id: string; input: Input; expected: unknown };

function parts(v: string): number[] {
  return v.split(".").map((p) => parseInt(p, 10) || 0);
}

function cmpParts(a: string, b: string): number {
  const pa = parts(a);
  const pb = parts(b);
  const n = Math.max(pa.length, pb.length);
  for (let i = 0; i < n; i++) {
    const x = pa[i] ?? 0;
    const y = pb[i] ?? 0;
    if (x < y) return -1;
    if (x > y) return 1;
  }
  return 0;
}

function cons1Ok(cons: string, ver: string): boolean {
  if (cons === "any") return true;
  if (cons.startsWith(">=")) return cmpParts(ver, cons.slice(2)) >= 0;
  if (cons.startsWith("<")) return cmpParts(ver, cons.slice(1)) < 0;
  return cmpParts(ver, cons) === 0;
}

function consOk(cons: string, ver: string): boolean {
  return cons.split(",").every((c) => cons1Ok(c, ver));
}

function consAll(conses: string[], ver: string): boolean {
  return conses.every((c) => consOk(c, ver));
}

function selectVer(versions: Entry[], conses: string[]): number {
  let best = -1;
  for (let i = 0; i < versions.length; i++) {
    if (consAll(conses, versions[i].version)) {
      if (best === -1 || cmpParts(versions[i].version, versions[best].version) > 0) {
        best = i;
      }
    }
  }
  return best;
}

function unionDeps(versions: Entry[], conses: string[]): Record<string, string> {
  const acc: Record<string, string> = {};
  for (const e of versions) {
    if (consAll(conses, e.version) && e.dependencies) {
      for (const [k, c] of Object.entries(e.dependencies)) acc[k] = c;
    }
  }
  return acc;
}

function chainSuffix(chain: string[], name: string): string[] {
  const r: string[] = [];
  let started = false;
  for (const c of chain) {
    if (c === name) {
      r.push(c);
      started = true;
    } else if (started) {
      r.push(c);
    }
  }
  return r;
}

class WState {
  cmap = new Map<string, string[]>();
  order: string[] = [];
  selected = new Map<string, string>();
  depmap = new Map<string, Record<string, string>>();
}

function walk(
  reg: Registry,
  name: string,
  cons: string,
  chain: string[],
  st: WState
): { ok: true; st: WState } | { ok: false; err: ResolveResult } {
  if (chain.includes(name)) {
    return { ok: false, err: { status: "cycle", packages: chainSuffix(chain, name) } };
  }
  const versions = reg[name];
  if (!versions) {
    return { ok: false, err: { status: "missing", package: name } };
  }
  const was = st.order.includes(name);
  st.cmap.set(name, [...(st.cmap.get(name) ?? []), cons]);
  if (!was) st.order.push(name);
  const conses = st.cmap.get(name)!;
  const sel = selectVer(versions, conses);
  if (sel === -1) {
    return { ok: false, err: { status: "conflict", package: name, constraints: conses } };
  }
  st.selected.set(name, versions[sel].version);
  if (!was) {
    const deps = unionDeps(versions, conses);
    st.depmap.set(name, deps);
    const chain2 = [...chain, name];
    for (const k of Object.keys(deps).sort()) {
      const r = walk(reg, k, deps[k], chain2, st);
      if (!r.ok) return r;
    }
  }
  return { ok: true, st };
}

function finSel(reg: Registry, st: WState): ResolveResult | null {
  for (const name of st.order) {
    const sel = selectVer(reg[name], st.cmap.get(name)!);
    if (sel === -1) {
      return { status: "conflict", package: name, constraints: st.cmap.get(name)! };
    }
  }
  return null;
}

function emitPlan(st: WState, name: string, visited: Set<string>, plan: PlanEntry[]): void {
  if (visited.has(name)) return;
  visited.add(name);
  const deps = st.depmap.get(name);
  if (deps) {
    for (const d of Object.keys(deps).sort()) emitPlan(st, d, visited, plan);
  }
  plan.push({ name, version: st.selected.get(name)! });
}

function resolve(input: Input): ResolveResult {
  const st = new WState();
  for (const k of Object.keys(input.root.dependencies).sort()) {
    const r = walk(input.registry, k, input.root.dependencies[k], [], st);
    if (!r.ok) return r.err;
  }
  const conflict = finSel(input.registry, st);
  if (conflict) return conflict;
  const plan: PlanEntry[] = [];
  const visited = new Set<string>();
  for (const name of st.order) emitPlan(st, name, visited, plan);
  return { status: "resolved", plan };
}

function deepEqual(a: unknown, b: unknown): boolean {
  if (a === b) return true;
  if (typeof a !== typeof b) return false;
  if (a === null || b === null) return a === b;
  if (Array.isArray(a) && Array.isArray(b)) {
    return a.length === b.length && a.every((x, i) => deepEqual(x, b[i]));
  }
  if (typeof a === "object" && typeof b === "object") {
    const ao = a as Record<string, unknown>;
    const bo = b as Record<string, unknown>;
    const ka = Object.keys(ao);
    const kb = Object.keys(bo);
    return ka.length === kb.length && ka.every((k) => deepEqual(ao[k], bo[k]));
  }
  return false;
}

function main(): void {
  const path = process.argv[2] ?? "../../cases/RESOLVER-CASES.json";
  const cases = JSON.parse(fs.readFileSync(path, "utf8")) as Case[];
  let all = true;
  for (const c of cases) {
    const ok = deepEqual(resolve(c.input), c.expected);
    all = all && ok;
    console.log(`CASE ${c.id} ${ok}`);
  }
  if (!all) process.exit(1);
}

main();
