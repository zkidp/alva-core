# Host feasibility record

## Local Windows host

- OS: Microsoft Windows 10.0.26200, x86-64
- Python: 3.14.0
- free space on `C:` at inspection: approximately 759 GB
- Docker CLI/runtime: unavailable
- persistent provider environment bindings: absent

The explicitly user-authorized OpenAI private key file was used only in process memory for the OpenAI canary. The separately supplied DeepSeek credential was used only in process memory for the DeepSeek canary. No credential bytes were written to the repository, raw evidence, reports, hashes, or remote host, and the process variables were cleared after the canaries.

## Candidate remote Linux evaluator

- OS: Ubuntu 22.04.5 LTS, x86-64
- Python: 3.10.12
- Docker: 29.1.5, Linux amd64
- memory reported by Docker: 16,461,811,712 bytes (approximately 15.3 GiB)
- filesystem: 210,779,168,768 total bytes; 112,073,789,440 free bytes at final capacity check
- other persistent mounts meeting 120 GB: none
- Docker reclaimable images: 2.805 GB (not deleted)
- OpenAI/DeepSeek environment bindings: absent in the inspected login shell; credentials were not transferred to this host

This host is not frozen as the evaluation backend. Its free persistent storage is below the protocol's 120 GB threshold. A `hello-world` Docker execution passed, but no repository, dataset, task, formal image, or scientific input was installed there.

## Read-only repository checks

- ALVA Core HEAD: `a2aff35ace5b853b4ba8a7190ffc708833c5faeb`, clean
- Paper 1 repository HEAD: `18b3df30f9d74cc99847d7a43d283bb4ac99205f`, clean
