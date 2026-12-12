# Build report

Status: **PASS**

- Builder: Tectonic 0.17.0 bundled LaTeX runtime
- Class: `\documentclass[10pt,conference]{IEEEtran}`
- Command: `tectonic -X compile main.tex --outdir build`
- Output: `paper2-review.pdf`
- PDF SHA-256: `fc74eb19fd5dc6e3c85601e87793a5617815a4d1b13c7e3f37f8b21b15d35922`
- PDF bytes: 128,315
- Page size: US Letter, 612 × 792 pt
- Pages: 7 total; main matter ends on page 7 before references begin in the lower part of the first column; references occupy page 7 only
- Figures: 2
- Tables: 3
- Citation commands: 9; bibliography entries rendered: 8; undefined references/citations: 0
- Numeric checker: PASS
- Anonymous source/metadata check: PASS (bounded); submission clearance remains author-owned

Every page of the final P1.1 PDF was rendered to PNG at 130 dpi and visually inspected. Figure labels, table rules, column flow, code listing, references, and page boundaries are readable; no clipping or overlap was observed. The 0.573 pt table-line overfull warning is sub-point and visually non-protruding. Remaining LaTeX warnings are font substitution/underfull spacing from the Tectonic environment and do not produce visible defects.

Generated figure bindings:

- `figure1-mechanism.pdf`: `f567c4c326e26864a5c42c2b0040f7bf20bb34592b1e74a9ed98fc8b6a3b9ae6`
- `figure2-all-pairs.pdf`: `bcfd8d87532ddc8a0b0a5ff5ffd265f4a38de8aa0ba64eed5bfbb4edfbb12d1b`
- `tables/frozen-results.json`: `1b8fa6c3dc98c70eb805cf71889a6f7d52223a74db381b0773d29a48efec8c6f`
- `MANUSCRIPT-METRIC-BINDINGS.json`: `1211f89c8f7edc2cd736b3d693f0e82b5cd018768045ca484f8e71bcf46c046f`

No claim relies only on successful LaTeX execution; the rendered pages and extracted PDF text were also checked.
