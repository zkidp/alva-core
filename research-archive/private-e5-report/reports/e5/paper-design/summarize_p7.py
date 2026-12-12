import csv
from collections import defaultdict

p = "/srv/alva/repos/alva-research-private/reports/e5/paper-design/P7-POWER-RESULTS.csv"
rows = list(csv.DictReader(open(p)))
print("cells", len(rows))

def f(x):
    return float(x) if x not in ("", None) else None

# select promising cells
sel = [r for r in rows if r["problems_J"] in ("24", "16") and r["rho_within_pair"] == "0.8" and r["base_TEXT_LOW_pass_q0"] == "0.6"]
for r in sel:
    print(r["problems_J"], "delta", r["interaction_delta"], "gamma_target", r["gamma_target"],
          "power", r["rejection_rate_alpha_05"], "gamma_med", r["median_estimated_gamma"],
          "low", r["mean_low_diff"], "high", r["mean_high_diff"])
print("--- type-I rows (delta 0) ---")
ti = [r for r in rows if r["interaction_delta"] == "0.0"]
from collections import Counter
print(Counter(r["rejection_rate_alpha_05"] for r in ti).most_common(12))
print("max power by J/rho/q0 for delta .2")
best = []
for key, grp in defaultdict(list).items():
    pass
g = defaultdict(list)
for r in rows:
    if r["interaction_delta"] == "0.2":
        g[(r["problems_J"], r["rho_within_pair"], r["base_TEXT_LOW_pass_q0"])].append(f(r["rejection_rate_alpha_05"]))
for k, v in sorted(g.items()):
    print(k, "mean", round(sum(v)/len(v),3), "max", max(v))
