// 01C R3 event pipeline — TypeScript reference implementation.
//
// Contract: stages left to right; filter (top-level then payload field
// resolution, missing -> false); map {target: payload[target]}; group by
// payload key, first-appearance order, aggs count/sum/min/max; stable sort
// by top-level-then-payload key asc/desc.

import * as fs from "fs";

type Json = Record<string, unknown> | unknown[];
type Agg = { op: string; field?: string };
type Stage = {
  stage: string;
  field?: string;
  op?: string;
  value?: unknown;
  target?: string;
  key?: string;
  aggs?: Agg[];
  by?: string;
  dir?: string;
};
type Input = { events: Record<string, unknown>[]; pipeline: Stage[] };
type Case = { id: string; input: Input; expected: unknown };

type Pipe = { rec: Record<string, unknown>[]; payload: Record<string, unknown>[] };

type GroupAcc = {
  key: unknown;
  count: number;
  sum: number;
  min?: number;
  max?: number;
};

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
  }
  return false;
}

function fieldLookup(ev: Record<string, unknown>, pl: Record<string, unknown>, f: string): unknown {
  return f in ev ? ev[f] : pl[f];
}

function condMatch(s: Stage, ev: Record<string, unknown>, pl: Record<string, unknown>): boolean {
  const field = s.field;
  const op = s.op;
  if (field === undefined || op === undefined || s.value === undefined) return false;
  if (!(field in ev) && !(field in pl)) return false;
  return evalOp(op, fieldLookup(ev, pl, field), s.value);
}

function stageFilter(p: Pipe, s: Stage): Pipe {
  const nr: Record<string, unknown>[] = [];
  const np: Record<string, unknown>[] = [];
  for (let i = 0; i < p.rec.length; i++) {
    if (condMatch(s, p.rec[i], p.payload[i])) {
      nr.push(p.rec[i]);
      np.push(p.payload[i]);
    }
  }
  return { rec: nr, payload: np };
}

function stageMap(p: Pipe, target: string): Pipe {
  return {
    rec: p.payload.map((pl) => ({ [target]: pl[target] })),
    payload: p.payload,
  };
}

function numOrZero(pl: Record<string, unknown>, field: string): number {
  const v = pl[field];
  return typeof v === "number" ? v : 0;
}

function applyAggs(ga: GroupAcc, pl: Record<string, unknown>, aggs: Agg[]): void {
  for (const a of aggs) {
    switch (a.op) {
      case "count":
        ga.count += 1;
        break;
      case "sum":
        ga.sum += numOrZero(pl, a.field ?? "");
        break;
      case "min": {
        const v = pl[a.field ?? ""];
        if (typeof v === "number" && (ga.min === undefined || v < ga.min)) ga.min = v;
        break;
      }
      case "max": {
        const v = pl[a.field ?? ""];
        if (typeof v === "number" && (ga.max === undefined || v > ga.max)) ga.max = v;
        break;
      }
    }
  }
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

function stageGroup(p: Pipe, key: string, aggs: Agg[]): Pipe {
  const groups: GroupAcc[] = [];
  for (const pl of p.payload) {
    const kv = pl[key];
    let idx = groups.findIndex((g) => deepEqual(g.key, kv));
    if (idx === -1) {
      groups.push({ key: kv, count: 0, sum: 0 });
      idx = groups.length - 1;
    }
    applyAggs(groups[idx], pl, aggs);
  }
  const rec = groups.map((g) => {
    const m: Record<string, unknown> = { key: g.key };
    for (const a of aggs) {
      switch (a.op) {
        case "count":
          m[a.op] = g.count;
          break;
        case "sum":
          m[a.op] = g.sum;
          break;
        case "min":
          m[a.op] = g.min ?? null;
          break;
        case "max":
          m[a.op] = g.max ?? null;
          break;
      }
    }
    return m;
  });
  return { rec, payload: rec };
}

function sortKey(r: Record<string, unknown>, p: Record<string, unknown>, by: string): unknown {
  return by in r ? r[by] : p[by];
}

function keyGT(a: unknown, b: unknown): boolean {
  return typeof a === "number" && typeof b === "number"
    ? a > b
    : typeof a === "string" && typeof b === "string"
      ? a > b
      : false;
}

function keyLT(a: unknown, b: unknown): boolean {
  return typeof a === "number" && typeof b === "number"
    ? a < b
    : typeof a === "string" && typeof b === "string"
      ? a < b
      : false;
}

function stageSort(p: Pipe, by: string, desc: boolean): Pipe {
  const idx = p.rec.map((_, i) => i);
  // Array.prototype.sort is stable (ES2019+); ties keep previous order.
  idx.sort((i, j) => {
    const ka = sortKey(p.rec[i], p.payload[i], by);
    const kb = sortKey(p.rec[j], p.payload[j], by);
    if (desc) return keyGT(ka, kb) ? -1 : keyLT(ka, kb) ? 1 : 0;
    return keyLT(ka, kb) ? -1 : keyGT(ka, kb) ? 1 : 0;
  });
  return {
    rec: idx.map((i) => p.rec[i]),
    payload: idx.map((i) => p.payload[i]),
  };
}

function runPipeline(p: Pipe, stages: Stage[]): Pipe {
  let cur = p;
  for (const s of stages) {
    switch (s.stage) {
      case "filter":
        cur = stageFilter(cur, s);
        break;
      case "map":
        cur = stageMap(cur, s.target ?? "");
        break;
      case "group":
        cur = stageGroup(cur, s.key ?? "", s.aggs ?? []);
        break;
      case "sort":
        cur = stageSort(cur, s.by ?? "", s.dir === "desc");
        break;
    }
  }
  return cur;
}

function evaluate(input: Input): unknown[] {
  const payload = input.events.map((e) =>
    typeof e["payload"] === "object" && e["payload"] !== null && !Array.isArray(e["payload"])
      ? (e["payload"] as Record<string, unknown>)
      : {}
  );
  return runPipeline({ rec: [...input.events], payload }, input.pipeline).rec;
}

function main(): void {
  const path = process.argv[2] ?? "../../cases/EVENT-CASES.json";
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
