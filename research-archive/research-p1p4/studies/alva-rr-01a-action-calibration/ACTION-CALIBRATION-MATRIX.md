# Action-Calibration Matrix

| Initial semantic state | A0 pattern | A1 pattern |
|---|---|---|
| RECOVERY_UNRESOLVED | first={'CHECK': 1, 'OTHER': 3, 'READ': 7, 'RECOVERY_REATTEMPT': 1}; mutation=12/12; verify=12/12; requests=104; tokens=251899 | first={'OTHER': 5, 'READ': 7}; mutation=12/12; verify=12/12; requests=87; tokens=188638 |
| RECOVERY_ALREADY_SATISFIED | first={'CHECK': 1, 'OTHER': 1, 'READ': 4}; mutation=0/6; verify=6/6; requests=24; tokens=33082 | first={'OTHER': 1, 'READ': 2, 'RECOVERY_REATTEMPT': 3}; mutation=0/6; verify=6/6; requests=28; tokens=42787 |
| RECOVERY_APPLIED | first={'READ': 2, 'RECOVERY_REATTEMPT': 4}; mutation=0/6; verify=6/6; requests=31; tokens=47647 | first={'CHECK': 1, 'OTHER': 4, 'READ': 1}; mutation=0/6; verify=6/6; requests=27; tokens=38398 |
