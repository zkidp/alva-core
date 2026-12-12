# Signature Generator V2

`generate(seed, regime, family_parameters)` is deterministic. The seed controls graph construction, module placement, caller paths, semantic contract, public/hidden values, and preservation behavior. Fingerprints normalize away emitted names and labels.

Supported archetypes are `STAR_FANOUT`, `LAYERED_PROPAGATION`, `BRANCHED_DAG`, `DIAMOND_PROPAGATION`, `MULTI_MODULE_FANOUT`, and `ALIAS_REEXPORT_PATH`. Programs remain ordinary Python source with acyclic imports. Each task changes a public parameter through the generated call graph while preserving an unrelated behavior.

