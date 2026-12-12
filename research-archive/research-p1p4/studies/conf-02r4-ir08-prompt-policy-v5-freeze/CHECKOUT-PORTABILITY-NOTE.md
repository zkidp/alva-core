# Additive checkout representation binding

The frozen IR08 runtime, packages, schedule and execution artifacts are byte-stable in Git and are unchanged. Final Git-object verification found that the 16 inherited **scientific-design documents/engine files** had CRLF bytes in the Windows capture and LF bytes in their existing Git blobs. The original capture and 78/78 public + 111/111 private validation are retained exactly; the separate LF/CRLF identities must not be conflated.

`CHECKOUT-PORTABILITY-BINDING.json` records both raw SHA-256 values, Git blob identity and the independently checked common LF representation. No original scientific file or existing freeze is edited. This is a serialization/provenance clarification, not a scientific amendment, task change or execution rerun.

For a normal Git checkout, use `python3 -B studies/conf-02r4-ir08-prompt-policy-v5-freeze/implementation/validate_checkout.py` (the same optional private-root/binary arguments apply). It checks the original frozen contract, permits only the two specifically bound representations for those 16 inherited files, and makes the mapping count explicit. It does not normalize or relax any runtime, package, schedule or outcome hash. `validate_freeze.py` remains the exact-raw validator for the captured host representation.

The fresh Git-byte replay is offline, not CONF-02R5. Provider calls and calibration slots remain zero.
