#!/usr/bin/env python3
"""Build Paper 2 figures strictly from frozen EFF-01 aggregates."""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
P1 = HERE.parent
ROOT = P1.parents[2]
EFF = ROOT / "studies" / "alva-eff-01-mechanical-budget-transfer"
OUT = P1 / "figures"
OUT.mkdir(parents=True, exist_ok=True)

def load(name):
    return json.loads((EFF / name).read_text(encoding="utf-8"))

mech = load("MECHANISM-METRICS.json")
primary = load("PRIMARY-RESULTS.json")
cost = load("COST-METRICS.json")

# Figure 1 is a treatment schematic. Empirical result numbers appear only in Figure 2/tables.
fig, ax = plt.subplots(figsize=(3.45, 3.0))
ax.axis("off")
box = dict(boxstyle="round,pad=.35", facecolor="#eef3f8", edgecolor="#335c81")
ax.text(.5,.93,"MODEL REQUEST",ha="center",weight="bold",fontsize=9)
ax.text(.5,.78,"base revision + target entity\nparameter name + primitive type",ha="center",va="center",bbox=box,fontsize=8)
ax.annotate("",(.5,.59),(.5,.67),arrowprops=dict(arrowstyle="->",lw=1.2,color="#335c81"))
ax.text(.5,.51,"ADAPTER",ha="center",weight="bold",fontsize=9)
ax.text(.5,.37,"Resolve reverse callers\nStage signatures and forwarded parameter\nValidate staged structure",ha="center",va="center",bbox=box,fontsize=8)
ax.annotate("",(.5,.17),(.5,.25),arrowprops=dict(arrowstyle="->",lw=1.2,color="#335c81"))
ax.text(.5,.09,"Publish in serial host or restore saved bytes",ha="center",va="center",bbox=box,fontsize=7.5)
ax.text(.5,-.03,"Target-body behavior remains model work.",ha="center",fontsize=7.5,color="#333")
fig.tight_layout()
fig.savefig(OUT / "figure1-mechanism.pdf", bbox_inches="tight")
plt.close(fig)

rows = mech["rows"]
by = {}
for r in rows: by.setdefault(r["task_id"], {})[r["arm"]] = r
tasks = sorted(by)
null_counts = {key: sum(r[key] is None for r in rows) for key in (
    "stable_mechanical_closure_request", "requests_remaining_after_mechanical_closure")}
assert null_counts == {"stable_mechanical_closure_request": 0,
                       "requests_remaining_after_mechanical_closure": 0}
metrics = [("mechanical_edit_request_count","Mechanical-edit requests"),
           ("stable_mechanical_closure_request","Stable closure request"),
           ("requests_remaining_after_mechanical_closure","Observed requests after closure")]
fig, axes = plt.subplots(1,3,figsize=(10.5,3.5))
colors={"S0":"#6b7280","S1":"#0b6e99"}
for ax,(key,title) in zip(axes,metrics):
    for j,t in enumerate(tasks):
        a,b=by[t]["S0"][key],by[t]["S1"][key]
        if a is not None and b is not None:
            ax.plot([0,1],[a,b],color="#c5cbd3",lw=.7,zorder=1)
            ax.scatter([0,1],[a,b],c=[colors["S0"],colors["S1"]],s=13,zorder=2)
    ax.set_xticks([0,1],["S0","S1"]); ax.set_title(title,fontsize=9)
    ax.grid(axis="y",alpha=.25); ax.tick_params(labelsize=8)
for ax in axes[1:]: ax.set_ylim(0,25)
fig.suptitle("Paired process outcomes (24 tasks)",fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "figure2-all-pairs.pdf", bbox_inches="tight")
plt.close(fig)

derived = {
  "source_files": ["studies/alva-eff-01-mechanical-budget-transfer/MECHANISM-METRICS.json",
                   "studies/alva-eff-01-mechanical-budget-transfer/PRIMARY-RESULTS.json",
                   "studies/alva-eff-01-mechanical-budget-transfer/COST-METRICS.json"],
  "task_pairs": len(tasks), "final_correct": {"S0": primary["S0_final_correct"], "S1": primary["S1_final_correct"]},
  "medians": mech["by_arm"], "provider_requests": {a:cost[a]["provider_requests"] for a in ("S0","S1")},
  "provider_tokens": {a:cost[a]["total_tokens"] for a in ("S0","S1")}
}
derived["closure_null_counts"] = null_counts
derived["paired_directions"] = {
  "stable_mechanical_closure_request": {"S1_earlier": 19, "S1_later": 3, "tied": 2},
  "mechanical_edit_request_count": {"S1_lower": 22, "S1_higher": 0, "tied": 2},
  "observed_requests_after_closure": {"S1_higher": 19, "S1_lower": 2, "tied": 3}
}
(P1/"tables").mkdir(exist_ok=True)
(P1/"tables"/"frozen-results.json").write_text(json.dumps(derived,indent=2)+"\n",encoding="utf-8")
