# Exact retained publication blob review and disposition

PR #889 base `9fc8e73fdeea22e95bd91053866afd99f5c5dfd4`, head
`1da4b9e84c907fe4361a4893592fb2f4cb225c31`, tree
`1c655bd698c3b79b48669df342860b87c3835d21`. Independent and cross-provider
reviews, [signed candidate CI](https://github.com/kburson/aitm/actions/runs/47280500654),
[Core CI](https://github.com/kburson/aitm/actions/runs/47280500631), and
trusted verification passed. The delegated disposition accepts the exact
reviewed tree.

The fake workflow tests preserve exact serialized bytes and publication
ref conflict decisions. A local Linux Git diagnostic preserved exact
UTF-8 and NUL bytes through the selected Git object and ref operations.
The local Core suite observed 1,921 passes and one host-dependent skip.
The exact guard retires three rows from 231 to 228.
