# P6 — Core Figure Specification

**Record:** `E5_P6_CORE_FIGURE_SPEC_01`

Central chain (left to right), with evidence markers per E5 family:

```text
Exposure → Attempt → Executor acceptance → Intended semantic transition
        → Obligation alignment → Outcome → Interaction burden
```

Evidence markers:

| Chain node | rename_entity | set_effect | migrate_signature |
| --- | --- | --- | --- |
| Exposure | yes (HYBRID tool present) | yes | yes |
| Attempt | 120/120 sessions | 81/120 sessions | 120/120 sessions |
| Executor acceptance | 180 ok / 0 rejected | 81 ok / 0 rejected | 6 ok / 329 rejected (canonical 0/60) |
| Intended semantic transition | delivered | delivered when adopted | **not delivered** |
| Obligation alignment | complete for mutation work | partial (OBL-001 only; 1/3 on mixed floor) | intended, unrealized |
| Outcome | ceiling 120/120 both arms | e2e d=0; obligation deltas all 0; OBL-002 bottleneck in both arms | family d=+0.0583 causally uninterpretable |
| Interaction burden | HYBRID lower (median paired −10,799 tokens; 14.4%) | no clear arm advantage | HYBRID costlier |

Figure composition requirements:

- Three rows (families), seven columns (chain), with solid arrows for realized steps and dashed arrows (or stop markers) where the chain breaks (migrate executor acceptance / transition).
- The set_effect row must show OBL-001 satisfaction and OBL-002 failure as separate obligations; it must **not** depict set_effect as a hidden positive treatment effect.
- Caption notes that exposure and attempt are not treatment; only the full chain supports outcome interpretation.
- Mermaid source is in `P5-CAUSAL-CHAIN-FIGURE-SPEC.md` (measurement wave); this spec governs the publication figure.
