# WF-02 common workflow repair

This package records the additive shared-interface repair after the frozen
WF-02 twelve-run developmental comparison. It does not replace, edit or rerun
that comparison.

Delivered components:

- `COMMON-WORKFLOW-CONTRACT.md`: the future T/T+V pagination, optional-impact,
  request admission and returned-action contract;
- `budget.py`: separated request-byte, counted/estimated input-token,
  cumulative actual-token and output-reserve accounting;
- `workflow.py`: common model-visible schemas and completed-response action
  drain, with conflict/tool/wall termination kept separate;
- `run_single_development.py`: exactly one W02-1/T development slot, never a
  twelve-run scheduler;
- `SINGLE-W02-1-T-CONFIG.json`: finite prospective configuration. It is
  configured but not executed by this commit.

Deterministic regression only:

```powershell
python -m py_compile studies/wf-02-common-workflow-repair/*.py
python studies/wf-02-common-workflow-repair/test_common_workflow.py -v
python studies/wf-02-common-workflow-repair/validate_package.py --core <core>
```

The future live invocation requires clean, origin-equal checkouts at the bound
commits and the exact bound compiler binary. It creates one fresh private
evidence directory and does not retry or replace the run. Only the public task
statement and application source enter the model-readable project; independent
acceptance remains in the host-owned trusted directory:

```text
python run_single_development.py --core <core> --binary <alva> \
  --credential-file <private-key-file> --evidence <new-private-directory>
```

No provider request was sent while preparing this package.
