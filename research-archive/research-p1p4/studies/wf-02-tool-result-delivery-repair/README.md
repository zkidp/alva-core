# WF-02 prospective tool-result delivery repair

This additive package corrects one Research adapter defect identified in `WF02-COMMON-DEV-01`. The Core `search` operation correctly returns a list. The prior adapter assumed every successful `result` was a dictionary and called `.get("error")`, replacing a valid search result with an `AttributeError`.

The prospective adapter reuses the existing common tool schemas and completed-response drain. It preserves successful list and dictionary payloads byte-for-byte at the Python value boundary and extracts a conflict code only from an explicit failed Workbench envelope. A business-level `error` field inside a successful payload is not a conflict. An unexpected host/adapter exception is returned as `UNEXPECTED_HOST_ADAPTER_EXCEPTION` and stops the action tail under the distinct `HOST_ADAPTER_EXCEPTION_HOLD` disposition.

The regression suite crosses a completed synthetic response, the action drain, the repaired adapter, a real Core Workbench, a function-call output, and construction of the next request. It covers nonempty and empty search lists, a normal read dictionary, structured out-of-range read rejection, stale conflict tail-stop, a successful payload containing an `error` field, and an unexpected host exception.

`run_synthetic_flow.py` executes `revision -> search -> read -> reversible edit -> check -> build` in a temporary source checkout using the real Workbench and the bound Core binary. It contains no provider or input-token counting code and does not implement W02-1.

This defect is a concrete tool-result delivery failure. It is not claimed to explain the full `WF02-COMMON-DEV-01` failure, which also exhausted token admission without attempting an edit. Historical configuration, requests, responses, results, impact state, and archives remain unchanged.
