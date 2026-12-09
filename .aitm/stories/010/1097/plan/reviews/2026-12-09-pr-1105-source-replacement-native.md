# #1097 replacement after #1105 source review

Replacement commit `3c2be4a48265e45597eb0385fd4b259838457948` · tree `4f2ffe3e785bacf7308143d0e1813a8f10d1a560`. Base `97d86d0965cf32ed2071df96fa8b757e96267c38`. Prior reviewed commit `d30c315af78c8636bbb96860c6ec5549398883a1`.

1. **Checkpoint write authorization.** The prior write authorizer already denied a changed pin because it calculated `allowed=allowed and requirement is None` after recording `SOURCE_CHANGED`. The prior test omitted the actual authorization and storage checks. The replacement returns `WriteAuthorization(allowed=False, origin=REGISTERED, reason=SOURCE_CHANGED)` immediately on failed live re-observation. The real backend refuses before writing. Sign-off reports the existing `conflict/recovery-terminal-source-changed` outcome from that denial. The tests model lost source, changed authored bytes and lost lease through a real `MemoryBackend`. Each case asserts denial, an unchanged snapshot and the absence of any close receipt, retrospective or journal append. A successful control writes all three. [Complete old/new authorizer and backend gate](review-authorizer-context-3c2be4a.txt)
2. **Planning conflict diagnosis and retry.** A stale journal read set refused before authorization and a competing unrelated planning mutation after successful re-observation each return their native diagnostic through the CLI result (`read-set-changed` and `snapshot-changed`). Neither case writes terminal data. The decision to stop retry is tied to the operation having proposed a checkpoint, independent of the diagnostic. Historically unpinned eligible conflicts retain their existing retry behavior. [Two expected failures against the prior frozen wheel](review-red-d30c315.log) · [Eight exact replacement cases](review-frozen-conflicts-3c2be4a48265e45597eb0385fd4b259838457948.log)

- [Frozen affected units](frozen-incumbents-3c2be4a48265e45597eb0385fd4b259838457948.log) passed all 269 tests.
- [Ruff lint and format](ruff-3c2be4a48265e45597eb0385fd4b259838457948.log), [external-call diff scanner](scanner-3c2be4a48265e45597eb0385fd4b259838457948.log) and Git whitespace checks passed.
- [Strict Core](strict-3c2be4a.log) passed 3,741 tests and all 87 strict coverage targets. Sign-off measured 481/496 lines and 166/182 branches. [Measured floors](../coverage-1097-3c2be4a/core-floor.json)
- [Full no-seed frozen native CLI](frozen-3c2be4a48265e45597eb0385fd4b259838457948.log) exited 0. The [validated proof index](frozen-proof-index-3c2be4a.json) pins the fixture `run-gytuldjg`, planning origin `e05653b90162673c844889bb8715744e2647e7ad` and canonical C42 receipt SHA-256 `c4854c247fafc8d0641f8561e0cdacd030fefb35056ab71284a907084a4fd8d0`. The installed route authored and authenticated the exact terminal operation. Evidence reopening and binding returned unavailable without changes to the refs or journal. The independent linked-worktree reader retained immutable proof after the work head moved to a different commit with the same tree. Live qualification refused, and repeating authored sign-off returned the original exact operation.

The exact native terminal planning origin is e05653b90162673c844889bb8715744e2647e7ad. Canonical receipt SHA-256 c4854c247fafc8d0641f8561e0cdacd030fefb35056ab71284a907084a4fd8d0. Original immutable checkpoint and native authored unverified sign-off replay matched after the same-tree work-ref move. Fresh typed recovery returned refused with recovery-terminal-source-changed. [Replacement proof index](../../reviews/2026-12-09-pr-1105-replacement-native-proof-index.json)

## Frozen installed command outcomes

```text
init-activated 0 completed not-applicable ['Verified committed policy and workflow at 7e53439cb8a1c8a03f72c6f4a81bc9812ff8776f.', 'For a shared planning branch, block deletion and force pushes, require linear hist
test-managed 0 completed not-applicable ['{"receipt": "/private/tmp/aitm-487-delivery/1097-implementation/run-gytuldjg/repo/.git/aitm/verification/runs/b1b7bdc78819ccfdff8248238d0a553acb0d643a499c5d0bdb7c2c578243f
signoff-unverified 0 completed not-applicable ['Code policy freshness: local-only.', 'Committed policy f95feab8996c80dc0bb85d2a1b8945ae7a284dc2 (configuration 34bcd3b32562f6cfb4bba7b41382588bcdfe09dbaeb5e9f904b001
reopen-exact-unverified 5 unavailable not-applicable ['Evidence-only reopening requires a registered recovery adapter.']
bind-exact-unverified-evidence 5 unavailable not-applicable ['Evidence binding requires existing recovery authority.']
replay-authored-original-unverified 0 completed not-applicable ['Retained exact sign-off for unverified.']
Verified ordinary unverified recovery hold e05653b90162673c844889bb8715744e2647e7ad
```
