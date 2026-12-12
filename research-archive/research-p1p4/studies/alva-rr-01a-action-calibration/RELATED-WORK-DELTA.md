# Related-Work Delta

This was a finite, targeted search conducted on 2026-09-16. It supports a bounded overlap statement, not an absolute novelty claim.

## Closest overlaps

- [Failure as a Process](https://arxiv.org/abs/2607.09510) studies 1,794 complete CLI-agent trajectories as temporal processes, including onset, observability, irreversibility, and recovery. It strongly motivates trajectory-level rather than terminal-only analysis. It does not isolate machine-readable recovery outcome semantics while holding tool capability and the underlying state transition fixed.
- [The Observability Gap](https://arxiv.org/abs/2603.26942) studies the mismatch between code/execution causes and output-level feedback in a Blender coding setting. Its diagnostic intervention supports intermediate observability, but the intervention adds code-level knowledge; it is not an outcome-label semantics isolation.
- [Feedback That Backfires](https://arxiv.org/abs/2608.23651) is the closest mechanism-level overlap found. It counterfactually pairs the same failed call with failure, success, or neutral messages and measures the probability of repeating the failed action. It therefore directly shows that harness feedback representation can alter later action probability. Its studied outcome is failed-call repetition in small instruction-tuned models and MBPP/tool simulations, rather than state-conditional allocation across continued repair, verification, mutation, and stopping in full recovery trajectories.
- [From Confident Closing to Silent Failure](https://arxiv.org/abs/2606.09863) characterizes false-success claims against environment-grounded outcomes and shows that surface completion proxies are unreliable. It overlaps RR-01A's concern with false-positive completion, but evaluates detection and prevalence rather than changing recovery-result semantics.
- [What Breaks When LLMs Code?](https://arxiv.org/abs/2605.30777) identifies fabricated success, constraint violations, and unsafe operational behavior in deployed coding assistants. It motivates failure transparency and safe halting, but is an incident taxonomy rather than a controlled semantics/action-allocation comparison.

## Bounded delta

The finite search found adjacent evidence for process-level failure analysis, intermediate observability, false-success detection, operational safety, and sensitivity to the representation of tool failure. It did not locate a study that jointly holds the model-facing tool capabilities and underlying state transition constant, changes only a machine-readable recovery outcome, and then decomposes action allocation by whether intent is unresolved, already satisfied, or applied.

RR-01A should therefore be positioned as a narrow descriptive extension at that intersection. The evidence does not justify claiming that no prior or concurrent work studies the same question, and RR-01A itself remains post-hoc rather than a prospective causal test.
