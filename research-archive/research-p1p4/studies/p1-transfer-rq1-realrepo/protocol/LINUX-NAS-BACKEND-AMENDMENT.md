# Linux evaluator plus LAN NAS amendment

This amendment supersedes Modal as the intended execution backend while preserving all prior Docker-capacity and Modal-authentication history.

## Binding

- fixed evaluator host: the previously inspected Ubuntu 22.04 x86_64 Linux host;
- Docker data root remains local at `/var/lib/docker`;
- LAN NAS endpoint: `192.168.1.114`;
- intended mountpoint: `/mnt/alva-nas`;
- NAS scope: raw provider archives, evaluator logs, scientific result archives, non-Docker downloads/cache, and large temporary research artifacts;
- Docker `data-root` and overlay storage must never use CIFS/SMB.

The fixed 120 GB free-space gate is superseded by empirical qualification on this exact backend with conservative cache/cleanup policy and a recommended 20 GiB local safety reserve. ENOSPC is infrastructure failure, not task/model failure. Study-owned immutable evidence may move to NAS only after size and SHA-256 verification and must never lose its only copy.

## Discovery result

The NAS responded to two ICMP probes. `cifs-utils` 6.14 and `smbclient` 4.15.13 were installed because they were absent. After authorized credential supply, Public was selected and mounted using SMB3. Both root and execution-user write validation passed. The raw/evaluator/logs/artifacts/cache/backups directories exist. Docker remains local.

Credentials are held only in the authorized root-owned 0600 system credential file, outside research evidence and Git. No credential value or digest belongs in research artifacts. Current infrastructure blocker: none observed.
