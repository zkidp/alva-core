# CONF-02R5 — Independent calibration on frozen V5

This node executes the exact 480-slot V5 schedule authorized by IR08. It does not modify the V5 pool, runner, task bytes, support treatment, scoring, thresholds, delta candidates, estimand, Core, or SANER paper.

`execution_host.py` is an operational wrapper around the hash-verified V5 runner. It verifies the complete public/private binding, performs one non-generation credential/input-token preflight, then runs slots in frozen order. During execution its public console and progress records expose only slot closure, archive integrity, provider/infrastructure state and request counts—not outcomes by arm, family or intended stratum.

The API credential is read once from SSH stdin and retained only in the detached child process memory. It is never placed in argv, an environment variable, a file, a log, a repository artifact, or a shell command. There is no retry or replacement path.

`freeze_results.py` was frozen before slot 001. It runs only after all 480 slot archives close and validates every archive hash before deriving CTRL-only bottleneck metrics, all three-arm cells, eligibility/headroom and the complete 243-combination-per-stratum threshold grid. It does not choose a threshold, delta, power decision, formal n, or formal task.

Raw requests, responses, trajectories, tasks and hidden material remain in private server evidence. Only sanitized results, counts and cryptographic bindings are committed after closure.

The Responses API behavior used by the inherited runner is documented by the official OpenAI Responses API: `POST /responses`, array-valued `output`, the six lifecycle status values, optional usage, and separate incomplete details. IR08's exact `invalid_prompt` scientific disposition is a protocol-owner rule, not claimed as provider-mandated semantics.
