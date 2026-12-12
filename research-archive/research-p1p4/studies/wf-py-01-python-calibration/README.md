# WF-PY-01 / PY-CAL-01

This additive package contains an idiomatic Python behavior twin for the WF-01
incremental build system and one raw-source familiarity calibration slot for
W02-1. It is not an ALVA-versus-Python superiority experiment.

The fixture retains the W02-1 baseline gap: dependencies absent from the live
manifest set are ignored. Qualification therefore requires B1-B11 and C1-C11
to pass twice while W02-1 fails specifically on missing-dependency rejection.

The model-facing workbench exposes only revision-bound `read`, `search`, exact
text `edit`, Python `check`, host-owned `test`, and `finish`. Test sources remain
outside the editable/readable project and commands execute inside a networkless
filesystem sandbox.
