# Canonical Fingerprints

- `PROGRAM_TOPOLOGY_FINGERPRINT`: hash of archetype, normalized node/module assignments, normalized call edges, roots, depth profile, degree profiles, and alias/re-export presence.
- `CHANGE_CONTRACT_FINGERPRINT`: hash of parameter type, normalized evolution kind, propagation obligation structure, typed-hole positions, public semantic relation, and preservation kind.
- `BEHAVIORAL_CONTRACT_FINGERPRINT`: hash of normalized output relation, public/hidden edge-case families, and regression obligation family.
- `COMBINED_FAMILY_FINGERPRINT`: hash of the preceding three fingerprints.

Human labels, emitted identifier spellings, and test IDs are excluded.

