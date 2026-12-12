#!/usr/bin/env bash
# One-command reproduction of the E3 frozen analysis + robustness suite.
# 14_verifier_crosscheck.py runs on the Linux server (needs ALVA binary +
# frozen fixtures) and is listed but not executed here.
set -euo pipefail
cd "$(dirname "$0")/scripts"
for s in \
  01_validate_evidence.py \
  02_build_run_table.py \
  03_build_task_table.py \
  04_primary_A1.py \
  05_primary_A2.py \
  06_guardrail_B.py \
  07_secondary.py \
  08_tables_figures.py \
  09_bayesian_hierarchical.py \
  10_two_part_model.py \
  11_leave_one_out.py \
  12_sensitivity.py \
  13_task_moderator.py \
  15_forest_moderator_figures.py
do
  echo "== $s"
  python3 "$s"
done
echo "== 14_verifier_crosscheck.py: server-side only (ALVA binary + fixtures)"
