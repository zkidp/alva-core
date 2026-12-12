# Server integration status 01

Date: 2026-08-29

Target: `<server>`, SSH user `ubuntu`.

Result:

```text
SSH authentication:                 PASS
Docker daemon:                      PASS (28.5.2)
root filesystem:                    11 GiB, 99% used
memory:                             449 MiB
swap before attempt:                0
existing server ALVA binary:        NOT E4 ELIGIBLE
binary-backed E4 rehearsal:         HOLD_SERVER_RESOURCE_PRESSURE
Luna calls:                         0
```

The existing `/home/ubuntu/alva/alva-linux` had SHA-256
`9146d00e6293ba7e8b8c4e2c5a2cdf24ecd30e7a7fc649a5d9988af8c956f9f9`
and exposed only the old `check|build|run|manifest` CLI. It does not match the
E4 frozen binary SHA-256
`eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23`.

The exact `alva/` source tree from core commit
`a2aff35ace5b853b4ba8a7190ffc708833c5faeb` was archived locally and uploaded
to a new isolated server directory:

```text
/home/ubuntu/e4-alva-a2aff35.tar.gz
/home/ubuntu/e4-harness-a2aff35/
```

No existing dirty checkout or replay data was modified. The first release
build reused `/home/ubuntu/alva-cd73ae8/alva/target` and was killed by the
kernel OOM killer. `dmesg` explicitly recorded `rustc` as the OOM victim.

To avoid deleting research data or historical Docker images, only the
re-downloadable APT package cache was cleaned (approximately 80 MiB), and an
exact temporary 128 MiB swap file `/swapfile-e4-a2aff35` was created with an
EXIT trap that performs `swapoff` and `unlink`. During the second build the
server stopped returning an SSH banner. Completion, binary SHA, and trap
cleanup could therefore not be verified in this session.

Required recovery check before any further action:

```text
1. restore/reboot the instance if SSH remains unavailable;
2. check whether /swapfile-e4-a2aff35 exists;
3. if present: sudo swapoff /swapfile-e4-a2aff35, then unlink it;
4. sha256sum /home/ubuntu/alva-cd73ae8/alva/target/release/alva;
5. proceed only if the SHA is exactly eeb8d437...b8cca23;
6. otherwise use a larger-memory runner or the frozen OCI image.
```

No compiler/AEP integration PASS, schema freeze, execution freeze, or model
authorization is claimed from this attempt.
