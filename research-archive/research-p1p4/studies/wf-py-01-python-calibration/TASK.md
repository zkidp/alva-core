# W02-1: reject missing dependencies before publishing builds

A manifest dependency must name another current manifest package. Reject any
missing dependency with nonzero exit and a diagnostic identifying both the
referrer and missing name. Detect this before changing existing output/state
file bytes or publishing any new output/state file, even if an earlier package
could otherwise build. Do not resurrect a removed package from old state.
Cycle rejection still applies. Valid graphs must retain existing behavior.
Creating empty administrative directories is allowed; publishing artifacts is
not. The behavior is checked for cold and previously built roots and for more
than one missing name.
