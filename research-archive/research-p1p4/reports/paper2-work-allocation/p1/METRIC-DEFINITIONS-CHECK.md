# Metric definitions check

- **Mechanical-edit request:** accepted effects change a mechanically required modeled signature or call arity.
- **Stable mechanical closure:** earliest request after which all required modeled signatures/arities match reference and remain correct through termination.
- **Observed generation requests after closure:** actual final generation requests minus closure request (`R_i-C_i`). This is not a budget measure.
- **Semantic-value closure:** earliest stable request after which all publicly evaluable semantics pass.
- **Final correctness:** check + public verifier + hidden acceptance + regressions PASS, with no unresolved treatment hole.
- Closure-producing request is included in requests through closure and excluded from post-closure requests.
- Null closure is retained as null and excluded only from closure-dependent medians.
- Mechanical, semantic, and verification classifications are non-exclusive.

Disposition: **PASS** against `CLOSURE-DEFINITIONS.md` and `finalize.py` at the frozen research start.
