import csv

p = "/srv/alva/repos/alva-research-private/reports/e5/paper-design/P7-POWER-RESULTS.csv"
rows = list(csv.DictReader(open(p)))
ok = [r for r in rows if float(r["rejection_rate_alpha_05"] or 0) >= 0.8]
print("cells power>=0.8:", len(ok))
for r in sorted(ok, key=lambda r: int(r["expected_formal_sessions"]))[:25]:
    print(r["problems_J"], "R", r["replicates_R"], "q0", r["base_TEXT_LOW_pass_q0"],
          "rho", r["rho_within_pair"], "delta", r["interaction_delta"], "gamma_t", r["gamma_target"],
          "power", r["rejection_rate_alpha_05"], "formal", r["expected_formal_sessions"],
          "calib", r["expected_calibration_sessions"], "gamma_med", r["median_estimated_gamma"])
print("--- power>=0.7 ---")
ok7 = [r for r in rows if float(r["rejection_rate_alpha_05"] or 0) >= 0.7]
for r in sorted(ok7, key=lambda r: int(r["expected_formal_sessions"]))[:12]:
    print(r["problems_J"], "R", r["replicates_R"], "q0", r["base_TEXT_LOW_pass_q0"],
          "rho", r["rho_within_pair"], "delta", r["interaction_delta"], "power", r["rejection_rate_alpha_05"],
          "formal", r["expected_formal_sessions"])
