# Failure-grounded repair slice

The research-side `mechanism.py` derives facts from the current Python source revision, public task contract, public verifier failure, and an AST-derived source dependency graph. It records failure identity, implicated declarations, exact source spans, callers, callees, direct source-call edges, preserved public constraints, and explicit unknowns.

It never reads hidden acceptance, regression probes, references, another trajectory, or treatment outcomes. It emits no patch, replacement text, repair sequence, target ranking, or speculative diagnosis. Source remains authoritative and ordinary exact text edit is the only mutation path. ALVA Core is not modified.
