# CONF-01A — Executable Calibration Contract Completion Amendment

## Final state

`HOLD_CONF_01A_PUBLIC_VERIFIER_UNDERSPECIFIED`

- Starting evidence HEAD: `daa29834481b0fde42886a67a95d2af1f66aeb9a`
- CONF-02 preflight HOLD: permanently retained
- Model generation calls: `0`
- Input-token qualification calls: `0`
- Calibration slots: `0`
- Formal tasks: `0`

## Narrow determination

All eight frozen `public_verifier` components parse and reproduce their
committed SHA-256 values. Each descriptor contains only:

```text
command = conf-public-verify
family = <family label>
public_cases = [0, 1, 2]
```

No descriptor defines an expected output, predicate, relation, invocation
arguments, working directory, or mapping from the family label and integer
cases to a pass/fail decision. Repository-wide inspection found no executable
`conf-public-verify` implementation outside the descriptor generator and a
zero-model fixture identity.

The corresponding frozen `reference` component contains only a template ID
and a hash commitment; it is not a reference source tree. The hidden-acceptance
and regression components similarly contain case numbers and seed tags but no
executable predicate or expected relation.

Consequently, multiple incompatible deterministic interpreters could consume
the same frozen descriptor bytes and return different public-verifier results.
Selecting any one of them would invent task-specific semantics. Section 4 of
the CONF-01A authorization explicitly forbids that action and requires this
HOLD.

## Pool decision

`CALIBRATION_POOL = POOL_PRESERVATION_NOT_ALLOWED`

The original component hashes remain byte-for-byte unchanged, but they do not
contain sufficient semantics for the required executable public and hidden
oracles. Executable calibration would require new scientific/task components,
so those changes cannot be presented as preservation of the original pool.

A prospectively fresh calibration pool, with executable predicates and
reference trees frozen before execution under the unchanged CONF-00 protocol,
is required. No provider-request contract, tool dispatcher, scorer, runner, or
token-admission implementation was frozen after this blocker was established.
