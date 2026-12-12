// 01C R2 policy — TypeScript reference implementation.
//
// Contract: every rule evaluated against subject; matched rules sorted by
// priority desc, id asc; deny overrides; else allow; else default; flags in
// evaluation order; default_applied = no allow/deny matched.

import * as fs from "fs";

type Cond = { field: string; op: string; value: unknown };
type Rule = { id: string; priority: number; if: Cond; then: string };
type Input = { rules: Rule[]; subject: Record<string, unknown>; default: string };
type PolicyResult = {
  decision: string;
  matched: string[];
  flags: string[];
  default_applied: boolean;
};
type Case = { id: string; input: Input; expected: unknown };

function scalarEq(a: unknown, b: unknown): boolean {
  return typeof a === typeof b && a === b;
}

function numCmp(op: string, a: unknown, b: unknown): boolean {
  if (typeof a !== "number" || typeof b !== "number") return false;
  switch (op) {
    case "gt":
      return a > b;
    case "gte":
      return a >= b;
    case "lt":
      return a < b;
    case "lte":
      return a <= b;
  }
  return false;
}

function evalOp(op: string, v: unknown, w: unknown): boolean {
  switch (op) {
    case "eq":
      return scalarEq(v, w);
    case "ne":
      return !scalarEq(v, w);
    case "gt":
    case "gte":
    case "lt":
    case "lte":
      return numCmp(op, v, w);
    case "in":
      return Array.isArray(w) && w.some((x) => scalarEq(v, x));
    case "not_in":
      return Array.isArray(w) && w.every((x) => !scalarEq(v, x));
  }
  return false;
}

function condMatch(c: Cond, subj: Record<string, unknown>): boolean {
  if (!(c.field in subj)) return false;
  return evalOp(c.op, subj[c.field], c.value);
}

function evaluate(input: Input): PolicyResult {
  const matched = input.rules
    .filter((r) => condMatch(r.if, input.subject))
    .sort((a, b) => b.priority - a.priority || a.id.localeCompare(b.id));
  const hasDeny = matched.some((r) => r.then === "deny");
  const hasAllow = matched.some((r) => r.then === "allow");
  const decision = hasDeny ? "deny" : hasAllow ? "allow" : input.default;
  const flags = matched
    .filter((r) => r.then.startsWith("flag:"))
    .map((r) => r.then.slice(5));
  return {
    decision,
    matched: matched.map((r) => r.id),
    flags,
    default_applied: !hasDeny && !hasAllow,
  };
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
  const path = process.argv[2] ?? "../../cases/POLICY-CASES.json";
  const cases = JSON.parse(fs.readFileSync(path, "utf8")) as Case[];
  let all = true;
  for (const c of cases) {
    const ok = deepEqual(evaluate(c.input), c.expected);
    all = all && ok;
    console.log(`CASE ${c.id} ${ok}`);
  }
  if (!all) process.exit(1);
}

main();
