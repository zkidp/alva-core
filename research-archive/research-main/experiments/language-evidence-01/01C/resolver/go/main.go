// 01C R1 resolver — Go reference implementation.
//
// Contract identical to the frozen Alva implementation: deterministic
// sorted traversal; highest satisfying version; dependency closure = union
// of dependencies of every satisfying version; missing/conflict/cycle;
// topological plan with lexicographic ties; root excluded.
//
// Note: Go has no sum types; the natural representation is a tagged struct
// with parallel fields (same shape as Alva's ResolveResult).
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"sort"
	"strconv"
	"strings"
)

type Entry struct {
	Version      string            `json:"version"`
	Dependencies map[string]string `json:"dependencies"`
}

type Root struct {
	Name         string            `json:"name"`
	Dependencies map[string]string `json:"dependencies"`
}

type Input struct {
	Root     Root              `json:"root"`
	Registry map[string][]Entry `json:"registry"`
}

type PlanEntry struct {
	Name    string `json:"name"`
	Version string `json:"version"`
}

// ResolveResult: tagged struct with parallel fields (Go idiom for variants).
type ResolveResult struct {
	Status      string
	Plan        []PlanEntry
	Package     string
	Constraints []string
	Packages    []string
	Message     string
}

type Case struct {
	ID       string          `json:"id"`
	Input    Input           `json:"input"`
	Expected json.RawMessage `json:"expected"`
}

type WState struct {
	cmap     map[string][]string
	order    []string
	selected map[string]string
	depmap   map[string]map[string]string
}

func newState() *WState {
	return &WState{
		cmap:     map[string][]string{},
		selected: map[string]string{},
		depmap:   map[string]map[string]string{},
	}
}

func cmpParts(a, b string) int {
	pa := parts(a)
	pb := parts(b)
	n := len(pa)
	if len(pb) > n {
		n = len(pb)
	}
	for i := 0; i < n; i++ {
		x, y := 0, 0
		if i < len(pa) {
			x = pa[i]
		}
		if i < len(pb) {
			y = pb[i]
		}
		if x < y {
			return -1
		}
		if x > y {
			return 1
		}
	}
	return 0
}

func parts(v string) []int {
	var out []int
	for _, p := range strings.Split(v, ".") {
		n, _ := strconv.Atoi(p)
		out = append(out, n)
	}
	return out
}

func cons1OK(cons, ver string) bool {
	if cons == "any" {
		return true
	}
	if strings.HasPrefix(cons, ">=") {
		return cmpParts(ver, strings.TrimPrefix(cons, ">=")) >= 0
	}
	if strings.HasPrefix(cons, "<") {
		return cmpParts(ver, strings.TrimPrefix(cons, "<")) < 0
	}
	return cmpParts(ver, cons) == 0
}

func consOK(cons, ver string) bool {
	for _, c := range strings.Split(cons, ",") {
		if !cons1OK(c, ver) {
			return false
		}
	}
	return true
}

func consAll(conses []string, ver string) bool {
	for _, c := range conses {
		if !consOK(c, ver) {
			return false
		}
	}
	return true
}

func selectVer(versions []Entry, conses []string) int {
	best := -1
	for i := range versions {
		if consAll(conses, versions[i].Version) {
			if best == -1 || cmpParts(versions[i].Version, versions[best].Version) > 0 {
				best = i
			}
		}
	}
	return best
}

func unionDeps(versions []Entry, conses []string) map[string]string {
	acc := map[string]string{}
	for _, e := range versions {
		if consAll(conses, e.Version) {
			for k, c := range e.Dependencies {
				acc[k] = c
			}
		}
	}
	return acc
}

func chainSuffix(chain []string, name string) []string {
	var r []string
	started := false
	for _, c := range chain {
		if c == name {
			r = append(r, c)
			started = true
		} else if started {
			r = append(r, c)
		}
	}
	return r
}

func contains(xs []string, x string) bool {
	for _, y := range xs {
		if y == x {
			return true
		}
	}
	return false
}

func walk(reg map[string][]Entry, name, cons string, chain []string, st *WState) (*WState, *ResolveResult) {
	if contains(chain, name) {
		return nil, &ResolveResult{Status: "cycle", Packages: chainSuffix(chain, name)}
	}
	versions, ok := reg[name]
	if !ok {
		return nil, &ResolveResult{Status: "missing", Package: name}
	}
	was := contains(st.order, name)
	st.cmap[name] = append(st.cmap[name], cons)
	if !was {
		st.order = append(st.order, name)
	}
	conses := st.cmap[name]
	sel := selectVer(versions, conses)
	if sel == -1 {
		return nil, &ResolveResult{Status: "conflict", Package: name, Constraints: conses}
	}
	st.selected[name] = versions[sel].Version
	if !was {
		deps := unionDeps(versions, conses)
		st.depmap[name] = deps
		keys := make([]string, 0, len(deps))
		for k := range deps {
			keys = append(keys, k)
		}
		sort.Strings(keys)
		chain2 := append(append([]string{}, chain...), name)
		for _, k := range keys {
			var r *ResolveResult
			st, r = walk(reg, k, deps[k], chain2, st)
			if r != nil {
				return nil, r
			}
		}
	}
	return st, nil
}

func finSel(reg map[string][]Entry, st *WState) *ResolveResult {
	for _, name := range st.order {
		sel := selectVer(reg[name], st.cmap[name])
		if sel == -1 {
			return &ResolveResult{Status: "conflict", Package: name, Constraints: st.cmap[name]}
		}
	}
	return nil
}

func emitPlan(st *WState, name string, visited map[string]bool, plan *[]PlanEntry) {
	if visited[name] {
		return
	}
	visited[name] = true
	for _, d := range sortedKeys(st.depmap[name]) {
		emitPlan(st, d, visited, plan)
	}
	*plan = append(*plan, PlanEntry{Name: name, Version: st.selected[name]})
}

func sortedKeys(m map[string]string) []string {
	ks := make([]string, 0, len(m))
	for k := range m {
		ks = append(ks, k)
	}
	sort.Strings(ks)
	return ks
}

func resolve(in *Input) *ResolveResult {
	st := newState()
	for _, k := range sortedKeys(in.Root.Dependencies) {
		var r *ResolveResult
		st, r = walk(in.Registry, k, in.Root.Dependencies[k], nil, st)
		if r != nil {
			return r
		}
	}
	if r := finSel(in.Registry, st); r != nil {
		return r
	}
	plan := []PlanEntry{}
	visited := map[string]bool{}
	for _, name := range st.order {
		emitPlan(st, name, visited, &plan)
	}
	return &ResolveResult{Status: "resolved", Plan: plan}
}

func resultToJSON(r *ResolveResult) map[string]any {
	switch r.Status {
	case "resolved":
		return map[string]any{"status": "resolved", "plan": r.Plan}
	case "conflict":
		return map[string]any{"status": "conflict", "package": r.Package, "constraints": r.Constraints}
	case "missing":
		return map[string]any{"status": "missing", "package": r.Package}
	case "cycle":
		return map[string]any{"status": "cycle", "packages": r.Packages}
	default:
		return map[string]any{"status": "error", "message": r.Message}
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
	path := "../../cases/RESOLVER-CASES.json"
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
		out, _ := json.Marshal(resultToJSON(resolve(&c.Input)))
		ok := deepEqual(out, c.Expected)
		all = all && ok
		fmt.Printf("CASE %s %t\n", c.ID, ok)
	}
	if !all {
		os.Exit(1)
	}
}
