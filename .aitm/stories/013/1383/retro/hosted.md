# #1383 · Hosted refresh and recovery

Manual qualification by Codex under explicit owner approval · 2026-12-21T16:17:08Z. Passed on [GitHub Pages](https://kburson.github.io/aitm/viewer/). Both records and all seven approved fields stayed unchanged. The snapshot identity and cutoff advanced. No maps or additional publication.

[PR #1391](https://github.com/kburson/aitm/pull/1391) passed [review](../plan/reviews/hosted-code.md) and automatic A ([50836057974](https://github.com/kburson/aitm/actions/runs/50836057974)). A valid request ([50836786833](https://github.com/kburson/aitm/actions/runs/50836786833)) exposed a missing environment value in the reusable job. No upload. The initial rejection is excluded. [PR #1393](https://github.com/kburson/aitm/pull/1393) moved manual jobs to direct environment binding and distinguished an empty value from a generation mismatch. [CI](../plan/direct-ci.md) and [review](../plan/reviews/direct-code.md) passed. Verified both merge parents and tree on 88a685b58fd2683e1209152c3b91e99355364986. Trunk checks passed [50840745495](https://github.com/kburson/aitm/actions/runs/50840745495), [50840745217](https://github.com/kburson/aitm/actions/runs/50840745217), [50840745059](https://github.com/kburson/aitm/actions/runs/50840745059), [50840745037](https://github.com/kburson/aitm/actions/runs/50840745037), [50840744966](https://github.com/kburson/aitm/actions/runs/50840744966), [50840744880](https://github.com/kburson/aitm/actions/runs/50840744880).

| Expected behavior | Run / attempt | GitHub result | Pages deployment | Pages artifact |
|---|---|---|---|---|
| Automatic A | [50841393255](https://github.com/kburson/aitm/actions/runs/50841393255) / 1 | success | 8731944604 | 17453739066 |
| Wrong generation rejected | [50842010175](https://github.com/kburson/aitm/actions/runs/50842010175) / 1 | failure | — | — |
| Held build cancelled | [50842154187](https://github.com/kburson/aitm/actions/runs/50842154187) / 1 | cancelled | — | — |
| Manual A recovery | [50842307613](https://github.com/kburson/aitm/actions/runs/50842307613) / 1 | success | 8732010839 | 17454308893 |
| Held A superseded before deploy | [50842545876](https://github.com/kburson/aitm/actions/runs/50842545876) / 1 | failure | — | 17453809747 |
| Coverage only | [50843093379](https://github.com/kburson/aitm/actions/runs/50843093379) / 1 | success | 8732118931 | 17456256134 |
| Retired A replay rejected | [50843315645](https://github.com/kburson/aitm/actions/runs/50843315645) / 1 | failure | — | — |
| Approved B | [50843685272](https://github.com/kburson/aitm/actions/runs/50843685272) / 1 | success | 8732192427 | 17456540974 |

Each negative run stopped at the intended step. A stayed available through the failed and interrupted refresh. Authority changed during a confirmed upstream hold. The downstream gate refused superseded A. Coverage-only withdrawal removed the Viewer and old digest routes. Replay failed. Retired five identified temporary A archives after digest checks and private preservation. No A restoration. Separate coverage archive 17455316647 (sha256:c588e7119bc3416ef9fa011428f32e2fb95836d06f5cf128c6d7c8c5d7b912ff) matched all 483 coverage files through each deployment.

- Prior manifest 6f8ca8b80918c186c9bfeebc31622d8dda6d665c9339ec6b9785976e961140cd at 2026-12-21T07:32:51Z
- Current manifest 4d3ff20f60eee70ee2f9c9cf073a97996e2c67670ce67ba54d23dd358c7e3d14 at 2026-12-21T13:49:02Z
- Current source 1917ab2ce2129779d38fae32177c7f9eeb77fa16
- Current snapshot SHA-256 04d81cd8ea5cf728659bbbfee8ad640e1dd370576488d436c8e1ce943ea871a4
- Current Pages archive sha256:f4d3275b83b89737d050efb28d29fe6ecc13adb95e0e8ac0848e7e65d3d6ecda

Anonymous HTTPS checks verified coverage, exact Viewer bytes, direct and alternate paths, absent obsolete and unapproved paths, unchanged validators and rejection of old validators. Chrome verified keyboard focus, narrow layout, links without offsite navigation and the stale indicator at 24 hours and one millisecond later using a controlled client clock. Forced reload confirmed withdrawal and then B. Cached and saved copies can survive withdrawal. This test covers the observed public endpoints under single-operator control. It cannot guarantee worldwide cache removal.

Cache observation · A forced-cache request still served A during withdrawal. Reload returned 404. After B deployed, one initial anonymous old-digest manifest request briefly returned the exact prior A bytes even though the authenticated B archive contained no A path. Direct and query-qualified retries returned 404. Three further passes over four old digest routes with and without a query returned 24 of 24 responses at 404. Two full anonymous B checks passed, each with ten positive and twenty negative routes plus validator checks. The primed browser held a 404 until reload fetched B. Retain the cache caveat for any future audience change.

The installed provider rechecked source eligibility. Local fallback passed before and after. Retained private receipts, archives and observations. Cost and Actual coverage are partial. Separate approval remains necessary for further publication. No #1241 pickup.
