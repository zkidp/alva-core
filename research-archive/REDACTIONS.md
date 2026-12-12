# Redactions

302 files were changed for privacy (168 in this Git directory, 134 in the Zenodo record). Each is listed in [`REDACTIONS.json`](REDACTIONS.json) with its original SHA-256, its new SHA-256 and the number of replacements per rule. These files no longer match the hashes in the original freeze manifests; originals are available from the author on request.

| Rule | Replacement | Occurrences |
|---|---|---:|
| R1 own server public IP | `<server>` | 6 |
| R2 own LAN address (outside third-party text) | `<lan-host>` | 7 |
| R3 author home directories (`/home/<name>/`) | `$HOME/` | 49 |
| R3 author Windows user paths (`C:\Users\<name>`) | `%USERPROFILE%` | 3071 |
| R5 personal e-mail addresses in third-party text | `<email>` | 19 |

## Deliberately left unchanged

- Container paths such as `/home/ubuntu/` and `/home/agent/` (generic, not personal).
- Paths, user names and IP addresses that are part of public third-party issue or benchmark text (for example under `research-egts/.../dataset-a/gold/` and `dataset-b/`), and test fixtures.
- Hash values inside reports and manifests.
- Internal evidence-root paths such as `/srv/alva/evidence/...` and `~/replay/...` (they identify no person or machine).
