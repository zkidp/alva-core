# Frozen developmental decision rule

Continue this candidate only if `A_fail_to_B_pass > A_pass_to_B_fail` and at least three distinct task families contain a BASELINE failure repaired by FACTS_TEXT or STRUCTURED_SLICE.

A stronger structure-specific continuation additionally requires `B_fail_to_C_pass > B_pass_to_C_fail` across at least two task families. Otherwise freeze `FAILURE_GROUNDED_REPAIR_SLICE_NO_DEVELOPMENTAL_SIGNAL`.

No NHST, p-value, result-based task replacement, or post-outcome rule change is allowed.
