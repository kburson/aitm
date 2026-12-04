# Exact setup input custody review

- PR #1002, base `7c84a27706da86075fd19b37c63443505bfc3f53`, head `c386d7ae5dd9d32a8434c4dd0bf9c9a1b03cf478`, tree `7b1dd02a5a4f68edd3262ac72ce539f87c798748`, binary patch SHA-256 `ac7a44e118d2295f9e8dc2bdc2be76e6db42573aaab6d5fec2ac71d6cfc0e53d`.
- Independent and Claude Sonnet 4.6 cross-provider reviews PASS. 102 focused checks passed. The offline configured fixture verified Unicode and spaces, precise remote argv, attached/detached paths, distinct Git failures and universal-newline behavior. Existing validation and input read ordering remain. Four direct entries retired.
- [Signed candidate Linux](https://github.com/kburson/aitm/actions/runs/47320474667) and [Core CI](https://github.com/kburson/aitm/actions/runs/47320474625) passed. Trusted subject digest `eb804b6397cff3dd0b47d00f76333a210c5c27cb33c2898789f5c72e2c463ed1`.
