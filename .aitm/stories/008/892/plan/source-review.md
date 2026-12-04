# Exact installation descriptor review and disposition

PR #893, reviewed tree `27be0c60b63429d23b94db2de1230db3ed0c286c`.
Independent and cross-provider source review passed. The delegated
disposition accepts that tree. Selected StateFilesystem reads preserve
the earlier exact bytes, anchored/explicit path, JSON and reconfiguration
policy. Fake preflight tests preserve the refusal cases. Existing native
state durability checks exercise exact reads.

[Signed candidate CI](https://github.com/kburson/aitm/actions/runs/47281935630),
[Core CI](https://github.com/kburson/aitm/actions/runs/47281935543),
exact guard and trusted verification passed. Local Core measured
1,922 passes and one host-dependent skip. Two filesystem guard rows retired.
