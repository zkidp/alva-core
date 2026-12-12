# P2-02 S1 Boundary Audit

The prototype remains source-authoritative. Its source revision hashes exact manifest bytes, sorted declared module/path identities and exact declared source bytes. The index retains only conventional path, qualified-name, signature, export, call and source-similarity facts. It stores no AIR handle, AIR node revision, RecoveryContext identity or transaction authority.

Task authority alone can introduce/retire/bind obligations; the verifier port alone records evidence and changes verification status. The future query surface is read-only and returns defensive copies. No provider client exists. No shadow AIR audit was performed, so it could not influence the HOLD.
