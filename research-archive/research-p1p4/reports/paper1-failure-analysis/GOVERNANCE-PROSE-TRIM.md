# Governance-Prose Trim Review

The current manuscript was inspected read-only at commit `885b1288e3809b0aaa96c5c4c49a70b6853fee6b` (main-text Git blob `2ef3fe0f77eaadaad6530b288789a5094d0c28ef`). No manuscript file was changed.

## Keep in the main text

- **Formal population and session count:** enough to establish the inferential unit and `2,448` formal positions.
- **The execution repair:** one compact sentence that one provider-budget incompatibility was frozen prospectively, one affected session was superseded, no valid session was rerun, and treatments/endpoints were unchanged. This materially affects validity.
- **Terminal-result semantics:** a provider response is not a successful trial; independent verification determines outcome.
- **RQ3 group semantics:** integration is judged by both intentions and joint verification, not commit/recovery return status. The present failure analysis makes this essential.
- **Append-only/no-outcome-dependent replacement principle:** one sentence in Methods or Threats.
- **Artifact availability and bound evidence hash:** one compact reproducibility sentence.

## Move to appendix/artifact

- Exact counts of preserved versus resumed positions (`1,089` and `1,358`) after the short repair disclosure.
- Detailed resolver vocabulary: “immutable identity,” “terminal resolver disposition,” provider-attempt retention, and selection mechanics.
- The count of `550` integrity/hash checks and the list of every bound manifest.
- Full chronology of pilot closure, formal admission, amendments, population replacement, provider repair, and resolver consumption.
- Repeated uses of “sealed,” “freeze,” “resolver,” “hash,” “supersession,” “admission,” and “governance” where ordinary experimental terms are sufficient.

## Suggested wording substitutions

| Current audit-oriented term | Main-text substitute | Preserve exact term where |
|---|---|---|
| sealed session/disposition | completed formal session/outcome | artifact schema and appendix |
| resolver | prespecified terminal-outcome rule | one definition, then appendix |
| freeze/frozen | prespecified or fixed before execution | hashes and artifact filenames |
| hash-bound | integrity-checked against archived inputs | reproducibility appendix |
| supersession | affected run was invalidated and replaced under a precommitted rule | incident note |
| admission | eligibility for formal execution | population-governance appendix |
| governance record | execution audit trail | artifact description |

## Recommended structural edit

Condense current Methods lines 290–321 to the common execution conditions, a two-sentence incident disclosure, and the distinction between operation return status and verified trial outcome. Condense “Decision integrity” to one paragraph. Move the exact resolver mechanics and 550-check inventory to an appendix table. Retain the Threats sentence acknowledging that the repaired timeline is less simple than uninterrupted execution.

This removes audit-report texture without concealing an event that bears on treatment validity or interpretation.
