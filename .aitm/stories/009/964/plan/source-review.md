# Exact retained review capsule custody review

- PR #1000, base `f52f3eb7b5102d8d67fad5ecf3ded96f5d6540f6`, head `6481b25050d6b353cc6ef0f692e422951075b47c`, tree `48ba8e740dd1a6ecacf36c1721207b47d2a63ede`, binary patch SHA-256 `96b9f99450bfac170f79530c0b454133b0a63ca58dc4538ea40cd35f559a8b47`.
- Independent and cross-provider reviews PASS. Forty-seven focused tests include both earlier exact Git protocol groups and the scoped capsule lookup. Native Linux verified non-ASCII names, exact bytes and umask-derived temporary creation modes. Existing malformed paths, collateral, excluded paths and missing blobs preserve original handling.
- Both caller and adapter use existing path validation. Exact `repository_path` returns the original value if canonical and otherwise raises, so passing its return into the selected filesystem preserves accepted filenames. No expanded path semantics.
- [Signed candidate Linux](https://github.com/kburson/aitm/actions/runs/47318891794) and [Core CI](https://github.com/kburson/aitm/actions/runs/47318891610) passed. Trusted subject digest `6f08d29d3c4ebe82225de52efe7a727636f0229a85dde30c051e4d73c1e9f92b`.
