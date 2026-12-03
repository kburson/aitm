# Independent source review of PR #746

**Disposition** · ACCEPT. Separate Codex review.

- Base `10de89e92e0e38f1ba0e748c9907d4e56dfa0eb6`
- Head `52a650ae3cc3b6094da73b8f2609be25d07d1f63`
- Reviewed tree `aac7371f5ac11a785e0894cdd2a6b18690b87e65`

The independent reviewer found that a directory sync failure after the atomic restore exchange could delete the prior store during staging cleanup. The corrected restore proves the expected pinned identities, attempts and verifies reversal and syncs both parents. When reversal or durability remains uncertain, the private stage is retained. A native Darwin scratch witness with injected EIO restored the exact prior inode and bytes. Credentialless tests cover exchange failure, reverse sync failure, interruption retention and the scope-publisher EEXIST successor. Native no-replace and exchange calls exercise the selected host filesystem adapter directly and verify exact inode and byte outcomes. The reviewer separately confirmed the final interruption change and ran 21 focused publication tests.

The subsequent worktree refresh exposed six stale restore staging fixture bindings in hosted CI. The same fakes now select the restore staging seam, preserving their earlier branch and exception assertions. The retained native fence witness still asserts exact exchanged inodes and sync order. All 10 local restore cases passed after those fixture corrections.

On an earlier mechanically refreshed tuple, hosted Core run 47045226327 attempt 1 failed the unrelated native process group probe. The process adapter, witness and shard implementation were unchanged. The bounded same-SHA retry succeeded on attempt 2, and signed product CI and native Darwin passed. The current tuple requires fresh hosted proof.

The H05 trunk refresh leaves all Usage source and tests byte-identical. The current exact signed CI run 47050288393 and Core gate passed.

Tested merge `de2831da319338395065bf325692bcd5d26b30a0`.
