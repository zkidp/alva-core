# VNext-03C — Recovery Interaction Attribution

Recovery-only SINGLE versus ITERATIVE comparison: 54 paired cases / 108
episodes, fixed OLD core and initial evidence, no RecoveryContext. See
[protocol](protocol.md). Developmental mechanism attribution only.

Completed: SINGLE 0/54, ITERATIVE 54/54. Read [results](results/SUMMARY.md),
[analysis QA](results/ANALYSIS-QA.md), and
[zero-call replay validation](results/REPLAY-VALIDATION.json).

From this directory:

```powershell
python -m unittest -v test_run.py
python run.py freeze --binary <pinned-OLD-alva.exe>
python run.py validate --binary <pinned-OLD-alva.exe>
# Commit and push the execution freeze before running.
python run.py run --binary <pinned-OLD-alva.exe> --key-file <private-credential-file>
python run.py aggregate --binary <pinned-OLD-alva.exe>
```

Private packages are created from the unchanged VNext-03 ignored evidence;
public freeze stores only hashes and schedule metadata. Never commit secrets,
raw sessions, patch bodies or hidden verifier inputs. An interrupted unsealed
episode is held for explicit incident handling, not silently rerun.
