# Prospective amendment recommendation

Classification: `API-ENCODING_ONLY`.

The failure is confined to the strict JSON Schema encoding of `read`. Its four properties are `revision`, `path`, `start_line`, and `line_count`, while `required` contains only the first two. The current provider requires every strict-schema property to be listed in `required`.

A prospective amendment should:

1. preserve the `read` capability, paging limits, default logical behavior, path visibility, revision binding, all task/support/scoring semantics, and all arms;
2. encode `start_line` and `line_count` as required fields, using a provider-supported nullable representation if omission/default semantics must remain expressible;
3. if nullable values are used, normalize `null` to the already frozen defaults (`1` and `100`) before the existing dispatcher logic, without adding information or capability;
4. freeze the amended schema, any minimal dispatcher normalization, new raw hashes, a full tool-by-tool token-count replay, and the existing zero-model execution qualification;
5. preserve the V2 pool and 480-slot schedule because no task, support, scoring, mutation, or selection semantics change and no calibration generation request has occurred.

Do not apply this amendment in IR03. Calibration remains unauthorized until the amended bytes and compatibility evidence receive separate prospective review.
