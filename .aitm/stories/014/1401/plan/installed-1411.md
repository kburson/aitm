# #1401 · Installed and hosted evidence

[Draft PR #1411](https://github.com/kburson/aitm/pull/1411) · Head 507be65cca2086cde122853bb45d94ec4f1d2d95 · Tree 6886378d7bbf6ad04ea0c0c8cb2ff13f80da2171 · Base trunk ef367568f32a01fd5f0e5350e7ecea676a80d65a. [Accepted plans](reviews/ordered.md). Controlled doubles only. No new bot or production access.

Initial 16 readiness cases failed on missing resolution. The hold control then caught a stopped operation. Catalog expansion initially had 51 failures. Local Ruff formatting and lint passed. Final provider suite 307 passed. Pinned compatibility 104 and current Core 203 passed separately. Both groups use the installed provider. The registered-runtime tests run with the current housekeeping API, absent on the old pin. The new adapter measured 149/149 statements and 52/52 branches. Provider total 93.61% statements, 83.88% branches. Core 5,203 units passed with unchanged package totals 86.90% lines and 78.81% branches. 42 focused Core lifecycle and effect cases passed.

Offline wheel SHA-256 bad6929b3f028357dd8613ec05cf2e5182fb0680e48e7486866e5841661e05ab. Installed with unchanged Core f60a177c36c1adfdcae9340fc1037cd99b11467b694dbf37b0ff1616f5b208da outside the checkout. Four separate scenarios for ready, push, refresh-source and retarget exercised the installed extension and the service resolver with pre-admitted synthetic facts. An independent SQLite double checked exact grants and applied conditional updates, then exited after durable effect without replying. For every operation two fresh read-only clients retrieved the exact receipt and refused a different claim, replay was denied and the ledger digest was unchanged. Each independent moved-base control recorded no effect. In a separate installed Core test the actual ordered effect authority and simulated store verified a published marker before the ready call, a pending result on lost response and two successful cold recovery reads with one send. No full CLI or live transport claim. Private client and double hashes a5a9bbe7221a044dc4cdb73510d3b6e7ca64ac0f9b956f1113a8f65c6b0d65fa and ef6b9541a5b27233e246410da3f09cdd3691eacf4b81e8083b06834df78754b2.

[CI jobs](checks-1411.json) passed on b756a85a3ad49dc7a697b78784b8713625120fa2 with both parents and exact tree verified via GitHub. Story integration: 591/10639 (5.56%). Trusted verifier held for workflow control review. Skips receive no credit.

## Handoff to #1176

Require an authenticated coordinator session supplying ordered bindings, host policy, reviewer and CI identities, genuine Core admission and a durable broker independently enforcing the grant, current PR and pins, stop and conditional send at effect time. Recheck live transport semantics on approved resources. The cooperative [machine review trial](2026-12-22-1401-roles.md) establishes review attribution only. Legacy publication, unmounted writes, redraft and merge remain refused. Merge requires exclusive atomic enforcement including base, PR and stop state. No general activation, migration or production release.

## Final verification · 2026-12-23T01:15:57.692318+00:00

The trusted trunk verifier [passed](verified-1411.json) with [reviewed tree disposition](reviews/source-1411.md). Native admission clear. All 29 executed GitHub checks passed. Five skips uncredited.
