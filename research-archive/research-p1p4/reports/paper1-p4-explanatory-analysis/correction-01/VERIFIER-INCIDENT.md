# Paper 1 verifier incident and bounded correction

Status: **CONFIRMED / ADDITIVE CORRECTION**. The frozen evidence is unchanged.

The formal SS1/SS2 model-stage verifier labels one predicate `BEHAVIOR`, but its implementation does not execute the program or the qualified vectors. It extracts integer literals from selected function bodies with a regular expression, discards zeros, sums the remaining literals, and compares the sum with the expected increment. The project compiler is executed separately. Calling this predicate an execution-based behavioral oracle in the manuscript was therefore incorrect.

This matters decisively for RQ2. The public task asks each affected caller to pass a deterministic step, while the R closure places `demo.app.run` first and labels it with `resolve_e_call_003`. Forty-nine R sessions thread the step through `dependent` and pass it from `run`; their final projects compile and produce the required public result, but the literal-position proxy cannot see the step inside the selected function bodies. Deterministic replay of the archived final sources finds all 49 frozen R failures satisfy the public executable semantics. Across the full R/S census, the post-hoc executable rescore is R 288/288 and S 288/288.

Consequences:

- The prespecified positive-gain hypothesis remains historically **FAIL**: the corrected descriptive result supplies no gain and no room for the preregistered +0.05 margin.
- The published-draft claim that R reduced correctness by 17.0 percentage points is withdrawn. That value describes the invalid proxy score, not demonstrated program behavior.
- The corrected executable rescore is post-hoc and is not substituted into the frozen confirmatory record.
- RQ1 used the same proxy. `RQ1-SEMANTIC-AUDIT.json` therefore reports a separate whole-census executable audit while retaining the original composite endpoint and its safety-sentinel HOLD.

`rescore.py` binds the original formal rows and verifier by SHA-256, reconstructs sources only from archived tool inputs/outputs, and performs no model or token-count calls.
