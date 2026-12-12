# Third-party material

This archive contains material that was not written for ALVA. It keeps its original license and is included only as research evidence.

## Source snapshots of open-source projects (removed)

Several studies captured a snapshot of a third-party open-source repository as `bundles/<ID>/repo/tree.tar` (and `tree.tar.gz`). These snapshots are **not** included. In their place each `repo/` directory has a `SOURCE.json` with the SHA-256 and size of every removed file; the sibling `CAPTURE-METADATA.json` records the upstream repository and commit. To reproduce, fetch the upstream repository at that commit and verify the archive hash.

## Third-party issue text

`bundles/<ID>/issue/` directories and the task datasets under `research-egts/` contain the text of public issues, pull requests and benchmark tasks from open-source projects (including SWE-bench tasks). That text is © its original authors and is included under the terms of the hosting platform and the projects' licenses for the purpose of research. Personal e-mail addresses in this material were replaced with `<email>`; see `REDACTIONS.md`. IP addresses that appear inside third-party issue text are part of the original public text and were left as is.

## Agent transcripts

Session transcripts and tool outputs (mostly in the Zenodo raw-data record) quote source code and documentation of the projects under test, as well as model outputs from the providers named in each study's freeze file (OpenAI and DeepSeek models).

## Benchmarks and tools

- SWE-bench tasks and the official SWE-bench evaluator (P1-TRANSFER).
- mini-SWE-agent (P1-TRANSFER agent loop).
- HumanEval-derived tasks (native MCP pilots in `core-research/`).
- DVC 3.60.0 and ripgrep source trees were used only to count search noise for SCALE-01; neither is redistributed here.

If you are an author of included third-party material and want it removed, please open an issue.
