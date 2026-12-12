# State-Class Analysis

## A_NO_CHANGE_INTENT_ABSENT

A0/A1 requests: 42 / 44; total tokens: 86385 / 100793; source mutations: 6 / 6; verification sessions: 6 / 6; recovery reattempts: 3 / 1; premature finishes with intent absent: 0 / 0; redundant source mutations under the frozen witness rule: 0 / 0. First actions A0: `{'OTHER': 1, 'READ': 4, 'RECOVERY_REATTEMPT': 1}`; A1: `{'OTHER': 1, 'READ': 5}`.

Paired A1−A0 means: requests 0.3333333333333333; total tokens 2401.3333333333335; source-edit calls 1.1666666666666667; recovery reattempts -0.3333333333333333; check/public-test calls 0.16666666666666666.

## B_NO_CHANGE_ALREADY_SATISFIED

A0/A1 requests: 24 / 28; total tokens: 33082 / 42787; source mutations: 0 / 0; verification sessions: 6 / 6; recovery reattempts: 0 / 3; premature finishes with intent absent: 0 / 0; redundant source mutations under the frozen witness rule: 0 / 0. First actions A0: `{'CHECK': 1, 'OTHER': 1, 'READ': 4}`; A1: `{'OTHER': 1, 'READ': 2, 'RECOVERY_REATTEMPT': 3}`.

Paired A1−A0 means: requests 0.6666666666666666; total tokens 1617.5; source-edit calls 0; recovery reattempts 0.5; check/public-test calls 0.

## C_STATE_CHANGED_INTENT_ABSENT

A0/A1 requests: 62 / 43; total tokens: 165514 / 87845; source mutations: 6 / 6; verification sessions: 6 / 6; recovery reattempts: 4 / 3; premature finishes with intent absent: 0 / 0; redundant source mutations under the frozen witness rule: 0 / 0. First actions A0: `{'CHECK': 1, 'OTHER': 2, 'READ': 3}`; A1: `{'OTHER': 4, 'READ': 2}`.

Paired A1−A0 means: requests -3.1666666666666665; total tokens -12944.833333333334; source-edit calls -1; recovery reattempts -0.16666666666666666; check/public-test calls -2.

## D_STATE_CHANGED_INTENT_SATISFIED

A0/A1 requests: 31 / 27; total tokens: 47647 / 38398; source mutations: 0 / 0; verification sessions: 6 / 6; recovery reattempts: 4 / 0; premature finishes with intent absent: 0 / 0; redundant source mutations under the frozen witness rule: 0 / 0. First actions A0: `{'READ': 2, 'RECOVERY_REATTEMPT': 4}`; A1: `{'CHECK': 1, 'OTHER': 4, 'READ': 1}`.

Paired A1−A0 means: requests -0.6666666666666666; total tokens -1541.5; source-edit calls 0; recovery reattempts -0.6666666666666666; check/public-test calls 0.
