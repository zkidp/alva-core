# VNext-04C read-only trajectory decomposition

Deterministic decomposition of the original 04B execution archive. This study
adds derived evidence only and makes zero model calls.

Run from the research repository root:

```text
python -B studies/vnext-04c-read-only-trajectory-decomposition/analyze_archive.py --archive ORIGINAL_ZIP --historical HISTORICAL_DIRECTORY
python -B studies/vnext-04c-read-only-trajectory-decomposition/analyze_archive.py --verify --archive ORIGINAL_ZIP --historical HISTORICAL_DIRECTORY
python -B studies/vnext-04c-read-only-trajectory-decomposition/test_decomposition.py
```

The source ZIP is opened read-only and never extracted. Public results exclude
request/response content, arguments, response IDs, native histories, program
bytes, reference answers, and hidden evaluator details.
