# PY-CAL-01 result

Decision: `FAMILIAR_LANGUAGE_ACTION_SIGNAL_PRESENT`.

The single raw-source Python calibration made one edit attempt on request 15;
it was accepted. Before that request, actual cumulative provider usage was
45,741 tokens. At action dispatch, after accounting for the response that
contained the edit, usage was 52,539 tokens. The model had received 8,199 bytes
of source payload through successful reads.

The edit added an up-front missing-dependency check to `topological_order`.
Python syntax/import check, W02-1, B1-B11 and C1-C11 all passed. Initial and
final source revisions differ. No host/adapter defect occurred.

The run used 18 generation requests and 18 tool calls: one revision, thirteen
reads, one edit, one check, one test and one finish. Five reads requested line
counts above the frozen 100-line maximum and received structured
`INVALID_READ_RANGE` results. All 18 input-count calls were measured; none used
fallback. Actual provider usage was 72,273 input tokens, including 62,854
cached input tokens, plus 2,455 output tokens, for 74,728 total.

The baseline qualification fixture comprises seven source files, 220 LOC,
7,500 UTF-8 bytes and 1,809 Python-tokenize tokens. B1-B11 and C1-C11 each
passed twice deterministically, while baseline W02-1 failed for the required
reason. The only documented portability qualification is that directory fsync
is attempted but tolerated where the platform does not support it.

This is a familiarity developmental signal only. It is not an ALVA-versus-
Python superiority result. No second Python run, Python semantic adapter, or
formal cross-language experiment was started.
