# Shard filesystem review and disposition

Independent review refused the first candidate because two portable
unit-floor fixture IDs were missing from the catalog. Both entries
were added and individually verified on both host projections.
Independent and cross-provider reviews passed corrected exact tree
`51ac56c08c749cd969e4c3c805df1cc140077114`. The delegated disposition
accepts this tree. Binary patch SHA-256
`64150bad99d84282424785ac6277ddb4e1a6135c54d6cf15cdc297e95192468b`.

Five raw calls move through selected evidence and scratch operations.
The narrow mkdir boundary preserves nested creation, ordinary umask
and refusal when the final lane already exists. The Linux ARM fixture
passed nested/double-run and selected collection receipt checks.
Duration schema, digest and fail-closed collection remain in callers.

[Signed Linux CI](https://github.com/kburson/aitm/actions/runs/47300351496)
and [Core CI](https://github.com/kburson/aitm/actions/runs/47300351437)
passed. Trusted verifier result pass, artifact 15823777694, archive SHA-256
`3f6322c605dc410c5479b2155a87e8fb5ae7890a8837d977d0c27ce41b55c6b3`.
