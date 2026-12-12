# P0 to P1 clarifications

1. The historical field `requests_remaining_after_mechanical_closure` is `R_i - C_i`, where `R_i` is the run's actual final generation-request count. P1 labels it **Observed generation requests after mechanical closure**. It is not cap-minus-closure, unused capacity, available budget, or guaranteed headroom.
2. The empirical treatment is the EFF-01 live Python AST adapter, not the earlier abstract Program/Store prototype and not an ALVA language implementation.
3. Python source remains authoritative. The adapter propagates supported signature/call structure; target-body behavior remains agent work. Actual unresolved typed holes were zero in this population.
4. Mechanical and semantic request classes can overlap. Null closure values are not imputed.
5. The 4/24 versus 6/24 direction does not pass the prospectively frozen utility gate and is not a reliable correctness-uplift claim.
6. Figure 1's code is a schematic reduction from the public task grammar, not a hidden/reference task excerpt. Figure 2 contains all pairs, not a median trajectory.
7. Paper 1 already states that local validity does not imply end-to-end utility and that mechanisms require mechanism-specific evaluation. P1 treats those as prior premises; its increment is EFF-01 and request-level work/closure measurement.
