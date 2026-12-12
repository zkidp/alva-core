// 01C R2 policy — Go reference implementation.
//
// Contract: every rule evaluated against subject; matched rules sorted by
// priority desc, id asc; deny overrides; else allow; else default; flags in
// evaluation order; default_applied = no allow/deny matched.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"sort"
)

type Cond struct {
	Field string `json:"field"`
	Op    string `json:"op"`
	Value any    `json:"value"`
}

type Rule struct {
	ID       string `json:"id"`
	Priority int64  `json:"priority"`
	If       Cond   `json:"if"`
	Then     string `json:"then"`
}

type Input struct {
	Rules   []Rule      `json:"rules"`
	Subject map[string]any `json:"subject"`
	Default string      `json:"default"`
}

type PolicyResult struct {
	Decision       string   `json:"decision"`
	Matched        []string `json:"matched"`
	Flags          []string `json:"flags"`
	DefaultApplied bool     `json:"default_applied"`
}

type Case struct {
	ID       string          `json:"id"`
	Input    Input           `json:"input"`
	Expected json.RawMessage `json:"expected"`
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
	case "not_in":
		xs, ok := w.([]any)
		if !ok {
			return false
		}
		for _, x := range xs {
			if scalarEq(v, x) {
				return false
			}
		}
		return true
	}
	return false
}

func condMatch(c *Cond, subj map[string]any) bool {
	v, ok := subj[c.Field]
	if !ok {
		return false
	}
	return evalOp(c.Op, v, c.Value)
}

func evaluate(in *Input) *PolicyResult {
	var matched []Rule
	for _, r := range in.Rules {
		if condMatch(&r.If, in.Subject) {
			matched = append(matched, r)
		}
	}
	sort.SliceStable(matched, func(i, j int) bool {
		if matched[i].Priority != matched[j].Priority {
			return matched[i].Priority > matched[j].Priority
		}
		return matched[i].ID < matched[j].ID
	})
	hasDeny := false
	hasAllow := false
	flags := []string{}
	ids := []string{}
	for _, r := range matched {
		if r.Then == "deny" {
			hasDeny = true
		} else if r.Then == "allow" {
			hasAllow = true
		} else if len(r.Then) > 5 && r.Then[:5] == "flag:" {
			flags = append(flags, r.Then[5:])
		}
		ids = append(ids, r.ID)
	}
	decision := in.Default
	if hasDeny {
		decision = "deny"
	} else if hasAllow {
		decision = "allow"
	}
	return &PolicyResult{
		Decision:       decision,
		Matched:        ids,
		Flags:          flags,
		DefaultApplied: !hasDeny && !hasAllow,
	}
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
	path := "../../cases/POLICY-CASES.json"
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
