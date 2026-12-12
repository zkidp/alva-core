// 01C R3 event pipeline — Go reference implementation.
//
// Contract: stages left to right; filter (top-level then payload field
// resolution, missing -> false); map {target: payload[target]}; group by
// payload key, first-appearance order, aggs count/sum/min/max; stable sort
// by top-level-then-payload key asc/desc.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"sort"
)

type Agg struct {
	Op    string `json:"op"`
	Field string `json:"field"`
}

type Stage struct {
	Stage  string `json:"stage"`
	Field  string `json:"field"`
	Op     string `json:"op"`
	Value  any    `json:"value"`
	Target string `json:"target"`
	Key    string `json:"key"`
	Aggs   []Agg  `json:"aggs"`
	By     string `json:"by"`
	Dir    string `json:"dir"`
}

type Input struct {
	Events   []map[string]any `json:"events"`
	Pipeline []Stage          `json:"pipeline"`
}

type Case struct {
	ID       string          `json:"id"`
	Input    Input           `json:"input"`
	Expected json.RawMessage `json:"expected"`
}

type Pipe struct {
	Rec     []map[string]any
	Payload []map[string]any
}

type GroupAcc struct {
	Key   any
	Count float64
	Sum   float64
	Min   any
	Max   any
	HasMin bool
	HasMax bool
}

func scalarEq(a, b any) bool {
	switch x := a.(type) {
	case float64:
		y, ok := b.(float64)
		return ok && x == y
	case string:
		y, ok := b.(string)
		return ok && x == y
	case bool:
		y, ok := b.(bool)
		return ok && x == y
	default:
		return false
	}
}

func numCmp(op string, a, b any) bool {
	x, ok1 := a.(float64)
	y, ok2 := b.(float64)
	if !ok1 || !ok2 {
		return false
	}
	switch op {
	case "gt":
		return x > y
	case "gte":
		return x >= y
	case "lt":
		return x < y
	case "lte":
		return x <= y
	}
	return false
}

func evalOp(op string, v, w any) bool {
	switch op {
	case "eq":
		return scalarEq(v, w)
	case "ne":
		return !scalarEq(v, w)
	case "gt", "gte", "lt", "lte":
		return numCmp(op, v, w)
	case "in":
		xs, ok := w.([]any)
		if !ok {
			return false
		}
		for _, x := range xs {
			if scalarEq(v, x) {
				return true
			}
		}
		return false
	}
	return false
}

func fieldLookup(ev, pl map[string]any, f string) (any, bool) {
	if v, ok := ev[f]; ok {
		return v, true
	}
	v, ok := pl[f]
	return v, ok
}

func condMatch(s *Stage, ev, pl map[string]any) bool {
	v, ok := fieldLookup(ev, pl, s.Field)
	if !ok {
		return false
	}
	return evalOp(s.Op, v, s.Value)
}

func stageFilter(p Pipe, s *Stage) Pipe {
	nr := []map[string]any{}
	np := []map[string]any{}
	for i, r := range p.Rec {
		if condMatch(s, r, p.Payload[i]) {
			nr = append(nr, r)
			np = append(np, p.Payload[i])
		}
	}
	return Pipe{Rec: nr, Payload: np}
}

func stageMap(p Pipe, target string) Pipe {
	nr := make([]map[string]any, 0, len(p.Payload))
	for _, pl := range p.Payload {
		m := map[string]any{target: pl[target]}
		nr = append(nr, m)
	}
	return Pipe{Rec: nr, Payload: p.Payload}
}

func numOrZero(pl map[string]any, field string) float64 {
	if field == "" {
		return 0
	}
	v, ok := pl[field]
	if !ok {
		return 0
	}
	x, ok := v.(float64)
	if !ok {
		return 0
	}
	return x
}

func applyAggs(ga *GroupAcc, pl map[string]any, aggs []Agg) {
	for _, a := range aggs {
		switch a.Op {
		case "count":
			ga.Count++
		case "sum":
			ga.Sum += numOrZero(pl, a.Field)
		case "min":
			if v, ok := pl[a.Field]; ok {
				if x, ok := v.(float64); ok {
					if !ga.HasMin || x < ga.Min.(float64) {
						ga.Min = x
						ga.HasMin = true
					}
				}
			}
		case "max":
			if v, ok := pl[a.Field]; ok {
				if x, ok := v.(float64); ok {
					if !ga.HasMax || x > ga.Max.(float64) {
						ga.Max = x
						ga.HasMax = true
					}
				}
			}
		}
	}
}

func stageGroup(p Pipe, key string, aggs []Agg) Pipe {
	var groups []*GroupAcc
	for _, pl := range p.Payload {
		kv := pl[key]
		idx := -1
		for i, g := range groups {
			if jsonEqual(g.Key, kv) {
				idx = i
				break
			}
		}
		if idx == -1 {
			groups = append(groups, &GroupAcc{Key: kv})
			idx = len(groups) - 1
		}
		applyAggs(groups[idx], pl, aggs)
	}
	rec := make([]map[string]any, 0, len(groups))
	for _, g := range groups {
		m := map[string]any{"key": g.Key}
		for _, a := range aggs {
			switch a.Op {
			case "count":
				m[a.Op] = int64(g.Count)
			case "sum":
				m[a.Op] = int64(g.Sum)
			case "min":
				if g.HasMin {
					m[a.Op] = g.Min
				} else {
					m[a.Op] = nil
				}
			case "max":
				if g.HasMax {
					m[a.Op] = g.Max
				} else {
					m[a.Op] = nil
				}
			}
		}
		rec = append(rec, m)
	}
	return Pipe{Rec: rec, Payload: rec}
}

func sortKey(r, p map[string]any, by string) (any, bool) {
	return fieldLookup(r, p, by)
}

func keyGT(a, b any) bool {
	x, ok1 := a.(float64)
	y, ok2 := b.(float64)
	if ok1 && ok2 {
		return x > y
	}
	xs, ok1 := a.(string)
	ys, ok2 := b.(string)
	if ok1 && ok2 {
		return xs > ys
	}
	return false
}

func keyLT(a, b any) bool {
	x, ok1 := a.(float64)
	y, ok2 := b.(float64)
	if ok1 && ok2 {
		return x < y
	}
	xs, ok1 := a.(string)
	ys, ok2 := b.(string)
	if ok1 && ok2 {
		return xs < ys
	}
	return false
}

func stageSort(p Pipe, by string, desc bool) Pipe {
	type item struct {
		rec, pl map[string]any
		key    any
	}
	items := make([]item, 0, len(p.Rec))
	for i := range p.Rec {
		k, _ := sortKey(p.Rec[i], p.Payload[i], by)
		items = append(items, item{p.Rec[i], p.Payload[i], k})
	}
	sort.SliceStable(items, func(i, j int) bool {
		if desc {
			return keyGT(items[i].key, items[j].key)
		}
		return keyLT(items[i].key, items[j].key)
	})
	rec := make([]map[string]any, 0, len(items))
	pls := make([]map[string]any, 0, len(items))
	for _, it := range items {
		rec = append(rec, it.rec)
		pls = append(pls, it.pl)
	}
	return Pipe{Rec: rec, Payload: pls}
}

func runPipeline(p Pipe, stages []Stage) Pipe {
	cur := p
	for _, s := range stages {
		switch s.Stage {
		case "filter":
			cur = stageFilter(cur, &s)
		case "map":
			cur = stageMap(cur, s.Target)
		case "group":
			cur = stageGroup(cur, s.Key, s.Aggs)
		case "sort":
			cur = stageSort(cur, s.By, s.Dir == "desc")
		}
	}
	return cur
}

func evaluate(in *Input) []map[string]any {
	pls := make([]map[string]any, 0, len(in.Events))
	for _, e := range in.Events {
		if p, ok := e["payload"].(map[string]any); ok {
			pls = append(pls, p)
		} else {
			pls = append(pls, map[string]any{})
		}
	}
	recs := make([]map[string]any, len(in.Events))
	copy(recs, in.Events)
	return runPipeline(Pipe{Rec: recs, Payload: pls}, in.Pipeline).Rec
}

func deepEqual(a, b []byte) bool {
	var av, bv any
	if err := json.Unmarshal(a, &av); err != nil {
		return false
	}
	if err := json.Unmarshal(b, &bv); err != nil {
		return false
	}
	return jsonEqual(av, bv)
}

func jsonEqual(a, b any) bool {
	switch x := a.(type) {
	case map[string]any:
		y, ok := b.(map[string]any)
		if !ok || len(x) != len(y) {
			return false
		}
		for k, v := range x {
			if !jsonEqual(v, y[k]) {
				return false
			}
		}
		return true
	case []any:
		y, ok := b.([]any)
		if !ok || len(x) != len(y) {
			return false
		}
		for i := range x {
			if !jsonEqual(x[i], y[i]) {
				return false
			}
		}
		return true
	default:
		return a == b
	}
}

func main() {
	path := "../../cases/EVENT-CASES.json"
	if len(os.Args) > 1 {
		path = os.Args[1]
	}
	raw, err := os.ReadFile(path)
	if err != nil {
		panic(err)
	}
	var cases []Case
	if err := json.Unmarshal(raw, &cases); err != nil {
		panic(err)
	}
	all := true
	for _, c := range cases {
		out, _ := json.Marshal(evaluate(&c.Input))
		ok := deepEqual(out, c.Expected)
		all = all && ok
		fmt.Printf("CASE %s %t\n", c.ID, ok)
	}
	if !all {
		os.Exit(1)
	}
}
