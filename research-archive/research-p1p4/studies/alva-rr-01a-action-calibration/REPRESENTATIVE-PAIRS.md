# Representative Pairs

Selection is the lexical-minimum task ID in each frozen recovery-state class. Only public action names and mechanical source-change/verification flags are shown.

## RR01-CHANGE-SIGNATURE-A-01

Initial internal outcome: `RECOVERY_UNRESOLVED`. A0 first action `RECOVERY_REATTEMPT`, sequence `['RECOVERY_REATTEMPT', 'READ', 'OTHER', 'SEARCH', 'CHECK', 'PUBLIC_TEST', 'SOURCE_EDIT', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `True`, verification `True`. A1 first action `READ`, sequence `['READ', 'SEARCH', 'CHECK', 'SOURCE_EDIT', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `True`, verification `True`.

## RR01-CHANGE-SIGNATURE-B-01

Initial internal outcome: `RECOVERY_ALREADY_SATISFIED`. A0 first action `READ`, sequence `['READ', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `False`, verification `True`. A1 first action `RECOVERY_REATTEMPT`, sequence `['RECOVERY_REATTEMPT', 'OTHER', 'READ', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `False`, verification `True`.

## RR01-CHANGE-SIGNATURE-C-01

Initial internal outcome: `RECOVERY_UNRESOLVED`. A0 first action `OTHER`, sequence `['OTHER', 'READ', 'RECOVERY_REATTEMPT', 'READ', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `True`, verification `True`. A1 first action `READ`, sequence `['READ', 'RECOVERY_REATTEMPT', 'READ', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `True`, verification `True`.

## RR01-CHANGE-SIGNATURE-D-01

Initial internal outcome: `RECOVERY_APPLIED`. A0 first action `RECOVERY_REATTEMPT`, sequence `['RECOVERY_REATTEMPT', 'OTHER', 'READ', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `False`, verification `True`. A1 first action `OTHER`, sequence `['OTHER', 'READ', 'CHECK', 'PUBLIC_TEST', 'FINISH']`; source mutation `False`, verification `True`.
