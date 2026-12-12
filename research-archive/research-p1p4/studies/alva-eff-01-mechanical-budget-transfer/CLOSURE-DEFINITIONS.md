# Closure Definitions

The definitions are inherited unchanged from SYNTH-02.

`STABLE_MECHANICAL_CLOSURE_REQUEST` is the earliest provider request after which every mechanically required modeled function signature and call arity matches the task reference and remains mechanically correct for the rest of the run. If closure is broken and re-established, the stable suffix determines the event; if never complete, it is null.

`SEMANTIC_VALUE_CLOSURE_REQUEST` is the earliest request after which all publicly evaluable task semantics pass and remain passing. Hidden acceptance is used only for final scoring.

Requests through closure include the closure-producing request; requests remaining exclude it. Work classification uses observable tool/edit effects, not model psychology.

