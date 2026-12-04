# Fast-shadow workspace filesystem disposition

Independent and cross-provider review passed exact tree
`d943c3de3249b4609f61097550bee7ad13fe6873`. The delegated disposition
accepts this tree. Binary patch SHA-256
`67ba2da843726c7c4faec43797d698325649d3b9617a989a3b5111175777a6cb`.

The selected filesystem preserves exact scratch names, archive data
filter, per-entry reads, raw mode and link values, path ordering and
digest bytes. Both host catalogs matched all seven collected tests.
The local Linux ARM native archive and fake exact-source checks passed.
Five direct rows retired with three precise selected boundaries.

[Signed Linux CI](https://github.com/kburson/aitm/actions/runs/47302924488)
and [Core CI](https://github.com/kburson/aitm/actions/runs/47302924687)
passed. Trusted verification passed for artifact 15825562827 with
archive SHA-256 `7b8703d2a907e0f1bed472f34cdb6bcb3a9413431e4e7e75e05c2da52bca0329`.
