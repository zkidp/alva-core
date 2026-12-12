# SS2 Arm Runtime Binding

| Property | PLAIN | STRUCTURED-EQUIVALENT | REPAIR-CLOSURE |
|---|---|---|---|
| Diagnostic source | same canonical object | same canonical object | same canonical object |
| Diagnostic form | deterministic text | canonical JSON | canonical JSON plus observational closure |
| Mutation capability | transactional text patch | transactional text patch | transactional text patch |
| Automatic mutation | forbidden | forbidden | forbidden |
| Transaction lifecycle | begin/stage/check/commit-or-abort | identical | identical |
| Compiler/check path | common | common | common |
| Functional verifier | common | common | common |
| Termination | common | common | common |

The repair closure is read-only evidence. It is neither a patch nor an
additional mutation mechanism.
