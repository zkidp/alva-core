# CL-00 — Cross-Language Representation Audit

This is a zero-generation-call, read-only audit of the frozen ALVA application,
the dehinted Python baseline, and five existing developmental trajectories. It
separates representation size, the W02-1 dependency slice, historical source
delivery, the DEV-04 semantic map, and observed actionability.

The reference dependency slice is host-side analysis material. It is never
written into a model request and must not be reused as a future solution hint.
Input-token counting uses exactly five calls to the Responses input-token
counting endpoint. No Responses generation endpoint exists in the audit code.

Run the zero-network audit first:

```text
python audit.py --archives <archive-directory> --output <empty-directory>
```

Then perform the frozen five-count pass:

```text
python audit.py --archives <archive-directory> --output <empty-directory> \
  --count --credential-file <credential-file>
```
