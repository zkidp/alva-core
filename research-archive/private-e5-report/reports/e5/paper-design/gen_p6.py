#!/usr/bin/env python3
"""P6 - paper evidence map csv/json + validation (no model)."""
import csv
import json
import re
from pathlib import Path

OUT = Path("/srv/alva/repos/alva-research-private/reports/e5/paper-design")

ROWS = [
    {
        "claim_id": "E1",
        "claim": "No general HYBRID correctness advantage was confirmed.",
        "evidence_source": "E5-FORMAL-EXPERIMENT-REPORT.md Sections 22/25/32; E5-FORMAL-RESULT-INDEX.json",
        "evidence_status": "confirmatory",
        "supporting_study_family": "E5 primary; all applicable families",
        "known_limitation": "family sample sizes small; nonsignificance not equivalence",
        "allowed_wording": "E5 did not confirm a general correctness advantage for HYBRID (H1 FAIL).",
        "prohibited_wording": "HYBRID has no benefit; TEXT is confirmed superior",
    },
    {
        "claim_id": "E2",
        "claim": "rename_entity functioning semantic route reduced paired interaction burden at ceiling correctness.",
        "evidence_source": "reports/e5/measurement-wave/P0-RENAME-EFFICIENCY-RESULT.json/.md",
        "evidence_status": "exploratory",
        "supporting_study_family": "rename_entity (40 tasks, 120 TEXT + 120 HYBRID)",
        "known_limitation": "ceiling pool; efficiency only; ALVA-only",
        "allowed_wording": "On correctness-ceiling rename tasks, HYBRID reduced paired interaction burden (median tokens -10,799; 14.4% relative to TEXT median).",
        "prohibited_wording": "semantic mutation is generally cheaper; obsolete 20.7% figure",
    },
    {
        "claim_id": "E3",
        "claim": "migrate_signature treatment was not functionally delivered.",
        "evidence_source": "mechanism-c/MIGRATE-TREATMENT-FIDELITY.json; measurement-wave P5 matrix",
        "evidence_status": "exploratory",
        "supporting_study_family": "migrate_signature (40 formal tasks)",
        "known_limitation": "diagnosis of frozen executor; no repaired-tool evidence",
        "allowed_wording": "Canonical migrate_signature invocations were rejected 60/60; family outcome cannot be attributed to the affordance.",
        "prohibited_wording": "migrate_signature improves HYBRID over TEXT",
    },
    {
        "claim_id": "E4",
        "claim": "set_effect obligation-level deltas are zero; no masked treatment effect.",
        "evidence_source": "measurement-wave/P3-OBLIGATION-LEVEL-RESULTS.json/.md",
        "evidence_status": "exploratory",
        "supporting_study_family": "set_effect (39 scorable tasks; C001 excluded)",
        "known_limitation": "scoring limited to parsed-predicate sessions",
        "allowed_wording": "Delta_OBL001/2/3 = 0, Psi = 0 (p = 1); adopted failures and TEXT failures concentrate on OBL-002.",
        "prohibited_wording": "binary scoring masked a positive set_effect treatment effect",
    },
    {
        "claim_id": "E5",
        "claim": "C001 formal outcomes are verifier artifacts (9 sessions).",
        "evidence_source": "mechanism-c/SET-EFFECT-CONSTRUCT-VERDICT.json; E5-D0-C001-SENSITIVITY.json",
        "evidence_status": "exploratory",
        "supporting_study_family": "set_effect C001 (TEXT/HYBRID/TV)",
        "known_limitation": "affects only C001; sensitivities leave verdicts unchanged",
        "allowed_wording": "C001 nine sessions were unevaluable due to a verifier path defect.",
        "prohibited_wording": "treating C001 outcomes as task evidence",
    },
    {
        "claim_id": "E6",
        "claim": "Static semantic-radius moderation is unsupported.",
        "evidence_source": "mechanism-c/E5-STATIC-MODERATOR-ANALYSIS.md; E5-MODERATOR-SENSITIVITY.json",
        "evidence_status": "exploratory",
        "supporting_study_family": "120 applicable tasks (C2/C3)",
        "known_limitation": "radius confounded with family; migrate arm broken",
        "allowed_wording": "Static semantic-radius features did not explain observed heterogeneity.",
        "prohibited_wording": "semantic radius moderates leverage (established)",
    },
    {
        "claim_id": "E7",
        "claim": "Agent tool experiments should separate five treatment-validity layers.",
        "evidence_source": "measurement-wave/P4-TOOL-TREATMENT-FIDELITY-PROTOCOL.md; P5-CLAIMS-AND-BOUNDARIES.md",
        "evidence_status": "methodological",
        "supporting_study_family": "all three families",
        "known_limitation": "synthesized from one program; not independently preregistered",
        "allowed_wording": "Tool exposure is not treatment; acceptance/transition/propagation/preservation/convergence must be validated.",
        "prohibited_wording": "framework presented as a tested causal theory",
    },
    {
        "claim_id": "H1",
        "claim": "A functional migrate_signature treatment may show interaction-contrast growth with coordination burden.",
        "evidence_source": "P7 study concept (design only)",
        "evidence_status": "hypothesis",
        "supporting_study_family": "migrate_signature (future repaired study)",
        "known_limitation": "no evidence yet; requires new experiment",
        "allowed_wording": "hypothesis: incremental HYBRID benefit over TEXT increases with structural coordination burden.",
        "prohibited_wording": "presenting hypothesis as conclusion",
    },
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "PAPER-EVIDENCE-MAP.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(ROWS[0].keys()))
        w.writeheader()
        w.writerows(ROWS)
    (OUT / "PAPER-EVIDENCE-MAP.json").write_text(
        json.dumps(ROWS, indent=1) + "\n", encoding="utf-8"
    )

    required = [
        "PAPER-CLAIM-HIERARCHY.md", "PAPER-EVIDENCE-MAP.csv", "PAPER-EVIDENCE-MAP.json",
        "PAPER-STRUCTURE-V2.md", "TITLE-CANDIDATES.md", "CORE-FIGURE-SPEC.md",
        "ABSTRACT-SKELETON.md",
    ]
    missing = [f for f in required if not (OUT / f).is_file()]
    title_md = (OUT / "TITLE-CANDIDATES.md").read_text(encoding="utf-8")
    titles = [ln for ln in title_md.splitlines() if re.match(r"^\d+\.\s", ln)]
    claims = (OUT / "PAPER-CLAIM-HIERARCHY.md").read_text(encoding="utf-8")
    structure = (OUT / "PAPER-STRUCTURE-V2.md").read_text(encoding="utf-8")
    checks = {
        "required_files_present": len(missing) == 0,
        "missing_files": missing,
        "evidence_map_rows": len(ROWS),
        "titles_count_in_8_12": 8 <= len(titles) <= 12,
        "claim_hierarchy_has_primary_and_secondary": (
            "## Primary contribution (one)" in claims
            and "## Secondary contributions" in claims
            and "## Explicit non-claims" in claims
        ),
        "structure_has_treatment_validity_spine": all(
            s.lower() in structure.lower()
            for s in (
                "Tool exposure is not necessarily treatment",
                "E5 confirmatory null",
                "Family-level treatment-state audit",
                "rename efficiency result",
                "set_effect null specificity result",
                "migrate treatment-fidelity failure",
                "Agent Tool Treatment-Fidelity framework",
            )
        ),
        "no_superiority_claim_in_titles": not any(
            re.search(r"(superior|better than|outperform)", t, re.I) for t in titles
        ),
    }
    (OUT / "P6-VALIDATION.json").write_text(
        json.dumps(checks, indent=1) + "\n", encoding="utf-8"
    )
    print(json.dumps(checks, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
