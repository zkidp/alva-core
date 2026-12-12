# ALVA-PAPER1-P4

Status: **PAPER1_P4_CORRECTED_REVISION_READY**

Next-experiment decision: **WRITE_WITH_EXISTING_EVIDENCE**. No new experiment is proposed or authorized by this decision.

All new analyses are post-hoc/descriptive and Codex-assisted. Research base: `b91684508b54ddfa4d74f6842af59c7304b923f5`; independent paper base: `18b3df30f9d74cc99847d7a43d283bb4ac99205f`. This commit adds only this analysis directory. The companion private branch is `codex/paper1-p4-integrated-draft`; it contains the complete manuscript, generated example, PDF and author-review materials.

## Completed

- Bound all 96 archive manifests and verified their payloads; analyzed the 95 scientific trajectories, preserving slot 013 as infrastructure-invalid.
- Dual-rendered 1,863 observations using frozen renderer bytes. Compact is longer in 1,860, shorter in three, equal in none: 5,203,128 vs 5,001,041 UTF-8 bytes (+4.04%). No fallback; 130 upstream truncations preserved; 72 generated observations never subsequently delivered.
- Reconciled all 1,455 archived request payloads in the optional fixed-history JSON-wire analysis. Actual observation-value wire shares: OpenAI 55.46%, DeepSeek 60.72%. These are not input-token shares.
- Reconciled 34 Submitted / 61 TOKEN_CAP with actual prior-usage admission and completed-action drain. No Submitted-only effect or unbounded cost estimate.
- Extracted the two preselected RQ2/RQ3 cases from original public source/tool records, without reference substitution or reasoning interpretation.
- Inspected E3 operation, analysis and result records; preserved its negative conclusion and issued no new study protocol.
- Completed English P4 and rendered review PDF in the separate private worktree. Numerical/claim, citation, layout and anonymity checks accompany that package.
- Added correction 01 after confirming that the formal SS1/SS2 `BEHAVIOR` predicate is a literal-position proxy rather than program execution. The full post-hoc RQ2 executable rescore is R 288/288 and S 288/288; the prior negative-direction interpretation is withdrawn.
- Audited all RQ3 recovery groups: the 43 negative pairs contain no state-changing recovery, 120 paired Git cases line-merge cleanly, and the eight state-changing A failures are confined to the S08 floor stratum.

## Explicit limits

`TOKEN_EFFECT_NOT_IDENTIFIED`: exact alternative-render token counts cannot be supported by tokenizer provenance. Byte/character and provider-recorded actual usage remain separate measurement levels. RQ2's original numeric failing input/expected/actual is unavailable in the selected record; the report does not manufacture it. RQ3 recovery success refers to the actual local check contract, not a claim that the tool certified both intentions. The fixed-history comparison does not identify alternate actions, total cost or causal mediation. Prior studies are not pooled. E3's full cumulative budget was not reconstructed from the selected documents and is not assumed equal to other studies.

The original RQ1 HOLD and frozen RQ2/RQ3 hypothesis dispositions remain historical records. RQ2's proxy-score negative effect is invalidated by correction 01 and is not presented as a correctness result. `TRANSFER_NOT_REPLICATED` remains unchanged. No exact token-compression, superiority, universal compactness or budget-rescue claim is made.

## Reproduction

Use Python 3 with Jinja2/PyYAML for the unchanged renderer and the frozen mini-swe-agent checkout identified in INPUT-BINDINGS.json. Run `analyze.py --raw <private extracted archive root> --mini <frozen upstream checkout>`, then `request_analysis.py` with its documented arguments, `extract_cases.py`, `bind_prior.py --private <authorized private worktree>` and `validate.py --raw <archive root>`. Raw transfer requests and responses stay outside Git; committed rows are derived measurements and original-case excerpts, not private provider dialogues.

This node: experimental generation calls **0**; input-token API calls **0**; scientific sessions **0**; Core changes **0**; historical evidence changes **0**. No submission/publication/contact, no merge to main, no automatic follow-on execution. Codex participation is disclosed; this is not AI-free development.

Byte provenance: local `.gitattributes` disables line-ending conversion for this new package. Input hashes refer to the exact materialized frozen files inspected on this Windows execution host, not implicitly to newline-normalized Git blobs. An independent replay must preserve those bound input bytes; a different checkout conversion is a binding mismatch, not permission to rewrite history.
