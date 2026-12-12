# P2-00 Research Charter

Status: **FROZEN HYPOTHESIS — NOT A RESULT**

## Primary thesis

A software-maintenance system may gain an architectural advantage when program evolution carries persistent identity, explicit obligations and revision-bound verification evidence, rather than requiring an agent to reconstruct these relationships repeatedly from source files and conversation history.

The research question asks whether those properties reduce repeated rediscovery and improve reliable multi-step evolution relative to strong source-first workflows. P2 does not assume the answer is yes.

## Non-claims

- ALVA replaces general-purpose languages.
- structured editing is universally superior to source text.
- stable identity is novel by itself.
- content-addressed code is novel by itself.
- transactions are novel by themselves.
- compiler success equals task correctness.
- natural-language intent can be automatically formalized.
- every historical requirement should remain forever.
- obligations can be weakened by an agent merely to make verification pass.
- semantic support is useful simply because it is available.
- current V2/VNext evidence already establishes the P2 thesis.

## Falsifier

The language-level thesis is weakened or rejected if a strong source-first system obtains comparable reliability and information economy using ordinary source authority plus external indexing and obligation tracking, without ALVA-style authoritative program state.

If SOURCE+EXTERNAL-OBLIGATION reaches comparable outcomes and cost, the required conclusion is: **“The useful capability can be implemented as tooling around conventional source-authoritative languages.”** This must not be reframed as an ALVA language win.
