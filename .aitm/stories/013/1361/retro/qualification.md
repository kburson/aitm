# #1361 · Fresh local verification

[Approved plan](https://github.com/kburson/aitm/blob/969e5548f47719b40cfb3376c0061de2074c03d9/.aitm/stories/013/1356/plan/implementation.md) · [PR #1368](https://github.com/kburson/aitm/pull/1368) · [Merged trunk](https://github.com/kburson/aitm/commit/0a55b817fe7fac973e4286948d1b5db71b96cfbb)

**Passed for private CLI use with synthetic authorities.** No live #1239 check, operator enrollment or standing acknowledgements. No new lifecycle authority. #1362 remains separate.

## Code and independent verification

- Baseline 5,079 Core units. The new tests first failed on missing imports. Further tests exposed reuse of the same cached facts, an unavailable verdict for a stale claim and an unhandled snapshot in place of a reader. The final 5,110 Core unit tests passed, including 31 new cases. All 189 provider tests passed, including 10 new cases. One new integration test exercised CLI dispatch against disposable Git, a temporary journal and injected hosted facts. The installed command audit also covers all three local routes and retains all original route assertions. Lint, formatting, types for changed modules and external-call checks passed.
- Grok 4.7 requested changes on fd208c808. The first Core tests mocked timestamp and parent drift too late. The revision replaced redundant exception cases with provider tests feeding simulated HTTP responses and real raw planning bytes through the reader, resolver, journal and verification. One changed parent file at a time preserved the other five pins. Seven distinct second-read failures exercised the adapter. No product code changed in this correction. Initial private receipt SHA-256 7681dc3797e1122e8ca52cedb1bccb5174915468bd8b858197223c916eb727a6.
- Grok 4.7 accepted SAR on b83931e9a76088f54622471788d034cafb2671bd and disputed two tests during XPR. Both passed on that commit, both normally and with a separate observer. The trace confirmed distinct facts in all seven completed CLI pairs and different planning revisions before stabilization. Grok 4.7 reviewed the trace and exact source and accepted XPR without further edits. Private receipts SHA-256 8c8056e22ace6cb7e981f999796e839384c38d18df033b32e1b3d60546f68b88 and e61fb7d85be8f576c8da641020b6db2c6cd747fdf29e653b53b0840f9f1304a2.
- The [first CI attempt](https://github.com/kburson/aitm/actions/runs/50702523143/attempts/1) failed in the unchanged Usage metadata inventory test before its deliberate edit, as observed during #1359. The [full rerun](https://github.com/kburson/aitm/actions/runs/50702523143/attempts/2) passed on the same commit. Root cause unconfirmed. No Usage changes.
- [Checks](checks.json) recorded 29 passes and 5 skips. [Trusted verification](verified.json) matched tree 11e88d875653cac797162e218ca9a74bfa85ca83. The merge parents matched b516a291b08de976a2265ad385f5623fbe738798 and b83931e9a76088f54622471788d034cafb2671bd. [Six trunk workflows](trunk-jobs.json) passed. All six private wheels reproduced. Candidate and trunk manifest SHA-256 were 2fab12e69d86c028e5659fdb98c5e990a41b85a26ac5ecf8180f0d76d4db7a86 and 133b091f6717e0375cec86421c4d2df32acfb9e0f92592ec71ca0aa925ab444e.

## Installed CLI rehearsal

Each build ran the absolute launcher in separate processes against its own disposable clone, synthetic v0 graph and private journal. The installed GitHub reader called a pinned fixture executable that only accepted GETs. No credentials or live hosted service were used. Each completed pair made 30 invocations. The scenario traces matched across builds, SHA-256 84fd6829c38b951776df67892cb661363ff2d9a480aaa7fdb0c04171cef9354b.

- Inspect returned the identity without enrollment. Verification before a claim returned unavailable.
- Simulated closure after execution returned stale and retained the receipt. Subsequent independent verification with restored authority succeeded. Replay performed two pairs of observations without a new execution. Closure on retry blocked reuse.
- Missing authority held on every route. Comment metadata and a stable unrelated planning descendant were accepted. An incidental parent edit held. Unit cases also exercised inconsistent heads, lost ancestry, board and relationship drift, failed receipts, substitution, missing inputs and timeouts.
- Each run ended with exactly one claim and result. Database bytes and modification times stayed unchanged through verification and replay. Each CLI invocation preserved refs and checkout status. The harness alone prepared and moved synthetic authorities. Workspace refs and anchor presence stayed unchanged during the exercise.

## Limits

New receipts include their planning revision. Older measurements without that provenance cannot establish ancestry. No migration or inferred provenance. A change restored between observations or made after the last read can evade detection. Local evidence remains advisory and cannot approve delivery. Live end-to-end qualification is still pending.

Manual signoff at 2026-12-21T01:03:13Z. Actual 0.605 hours is partial elapsed status reconstruction from Dev at 2026-12-21T00:26:55Z, including waits. [Agent cost](agent-cost.md). #1356 remains open. #1362 remains in Backlog.
