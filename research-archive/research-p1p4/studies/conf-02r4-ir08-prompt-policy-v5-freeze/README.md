# CONF-02R4 IR08 — prompt-policy disposition and fresh V5

This is the prospective amendment/qualification node, not a calibration run. See `CONF-02R4-IR08-STATUS.md`, the exact predicate, precedence and execution-contract manifests. Prior evidence is append-only. Raw/private task material is not committed here.

## Implementation scope

Compared with the IR07 frozen runtime, only the copied `run_calibration.py`, `event_runtime.py` and `session_runner.py` change executable behavior: precise prompt-policy disposition, slot-local continuation, correctness/classification override and explicit unknown-cost accounting. Nine inherited modules/validators keep their frozen raw SHA-256. New qualification/collection/freeze tools do not contact providers.

`Provider.generate` archives raw bytes before parsing. `execute_slot` consumes its dedicated rejection exception and closes the slot normally; `execute_schedule` advances only after ordinary returns and continues to propagate infrastructure failures. This exact scheduler path, not a substitute loop, is tested offline.

## Read-only validation

From the repository root:

```sh
python3 -B studies/conf-02r4-ir08-prompt-policy-v5-freeze/implementation/validate_freeze.py
```

On the qualified Linux host add `--private-root /srv/alva/execution/conf-02r4-ir08-v5/private-qualified --binary /srv/alva/evidence/ss2-execution-prep/g1/bin/alva`. This validates hashes without provider calls or calibration execution.

Offline source commands used, from `/srv/alva/execution/conf-02r4-ir08-v5`:

```sh
python3 -B implementation/prepare_fixture.py
python3 -B private/private_pool_builder.py
python3 -B implementation/qualify_pool.py --packages private/packages --binary /srv/alva/evidence/ss2-execution-prep/g1/bin/alva --output private/QUALIFICATION-RAW.json
# First qualification failure retained. No seed redraw. Pre-freeze additive
# correction only materializes the intended two wrong functions correctly:
python3 -B private/correct_variant_materialization.py
python3 -B implementation/qualify_pool.py --packages private-qualified/packages --binary /srv/alva/evidence/ss2-execution-prep/g1/bin/alva --output private-qualified/QUALIFICATION-RAW.json
python3 -B implementation/zero_model_validate.py --packages private-qualified/packages --binary /srv/alva/evidence/ss2-execution-prep/g1/bin/alva --output-root zero-model --result private-qualified/ZERO-MODEL-RAW.json
python3 -B implementation/lifecycle_validate.py --package private-qualified/packages/CONF-CAL5-C-SIGNATURE-01.json --binary /srv/alva/evidence/ss2-execution-prep/g1/bin/alva --output-root lifecycle --result private-qualified/LIFECYCLE-RAW.json
python3 -B implementation/prompt_policy_validate.py --packages private-qualified/packages --binary /srv/alva/evidence/ss2-execution-prep/g1/bin/alva --fixture fixture/invalid-prompt.raw.json --output prompt-policy --result private-qualified/PROMPT-POLICY-RAW.json
python3 -B implementation/collect_evidence.py
```

Generation, correction and evidence collection use exclusive creation. Do not rerun them in the preserved directories. Test replays, if explicitly requested, must use separate disposable output locations and must never enter calibration denominators.

The private archive includes the original failed qualification, original builder/root/packages, additive correction, operative packages and all offline raw evidence. Public manifests export identities, hashes and mechanical checks only. Zero independent provider/model calls does not mean zero model-assisted development: current Codex authored this preparation.

No change to Core, SANER, support wording, provider policy settings, T4, thresholds, delta, estimand or formal design. No policy evasion; no reading V4 task/model outcomes. Do not execute CONF-02R5 from this node.
