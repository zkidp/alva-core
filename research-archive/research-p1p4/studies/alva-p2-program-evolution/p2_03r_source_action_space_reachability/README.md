# ALVA-P2-03R Source Action-Space Reachability Audit

This additive, zero-model package audits whether the exact common P2-03 source-first tool surface can mechanically reach a verifier-passing state for every frozen transition. It does not rerun or alter P2-03 and does not modify `alva-core`.

Run `audit_tool_surface.py`, then `construct_witnesses.py`, then `build_analysis.py`. Validate the frozen outputs with `validators/validate_p2_03r.py`.
