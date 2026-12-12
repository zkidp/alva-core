# RR-01 Prospective Developmental Protocol Draft

Classification: small prospective developmental mechanism study; not formal or confirmatory.

## Question and treatment

Does truthful intent-aligned recovery outcome reporting increase the probability that a coding agent restores all explicit public program intentions after stale-state recovery, when recovery capabilities and resulting state transitions are held fixed?

A0 and A1 follow `A0-A1-ISOLATION-CONTRACT.md`. Twenty-four admitted tasks yield 48 fresh sessions. A deterministic concurrent writer replaces a second stochastic writer. It applies the frozen public perturbation exactly once after the base revision is fixed and before recovery, guaranteeing the stale boundary without adding cross-agent sampling noise.

## Primary endpoint

`FINAL_JOINT_INTENT_CORRECT` requires all of:

- the agent's original explicit public intent is satisfied;
- the deterministic concurrent writer's public intent remains satisfied;
- compiler/check passes;
- the independent public structural/behavioral verifier passes.

The public verifier is separate from the recovery witness implementation. Hidden/reference material is terminal-evaluation-only and never appears in prompts, tool output, selection, or recovery reasons.

## Secondary outcomes

- false-positive recovery-completion labels;
- additional post-recovery actions and recovery reattempts;
- time, requests, tools, and tokens;
- recognition of already-satisfied cases;
- unresolved-to-correct and unresolved-to-incorrect transitions;
- accepted stale writes, partial application, lost concurrent intent, and invalid integration.

False-positive `SUCCESS` reduction is near-treatment evidence, not the primary utility endpoint. Results are reported per task pair and by operation/state class before any aggregate. No significance or superiority claim is planned.

RR-00.5 does not authorize or execute this protocol.
