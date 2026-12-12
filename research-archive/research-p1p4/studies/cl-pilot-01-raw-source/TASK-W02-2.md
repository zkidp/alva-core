# W02-2: explicit targeted builds

Add `ALVA_BUILD_TARGETS`, a comma-separated set of requested package names.
Absent or empty means the existing all-packages build. Nonempty input accepts
duplicate names but rejects empty list elements or unknown names with nonzero
exit and a useful diagnostic before publishing output/state changes.
Build/report exactly requested packages plus their transitive prerequisites,
once each, in the existing deterministic topological order. Do not build or
report reverse dependents unless requested. Unrelated source files need not be
read. Persist only participating packages; later full builds must correctly
catch up on changed prerequisite outputs. Config invalidation still applies.
