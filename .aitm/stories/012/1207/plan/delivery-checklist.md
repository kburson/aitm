# Delivery checklist for #1207

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T20:10:23.474Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Integrate authenticated enrollment, strategy, roster, allocation, pricing and native proof with opt-in Core close, immutable receipts, replay and recovery. Preserve v1 and protect v2-owned scopes.
- 2026-12-16T20:10:25.972Z **Dev** — Dedicated metrics1207 actor in isolated codex/1207-metrics worktree from ea38ac97c852d55b192f2d24fa0d00e0a1542971, separate PR to trunk. No native holds.
- 2026-12-16T20:28:14.442Z **Test** — [[Metrics 08] Reconcile delivery metrics at close and after recovery](https://github.com/kburson/aitm/pull/1223) into trunk. Head `b68b9d1a11454206c83298af5d8fb4f41afa3dca`, tree `71f972dbd498fdb3df6bb729003d1eee4d58d928`, base `ea38ac97c852d55b192f2d24fa0d00e0a1542971`. Integrate authenticated enrollment, strategy, roster, allocation, pricing and native proof with opt-in Core close, immutable receipts, replay and recovery. Preserve v1 and protect v2-owned scopes.
4,694 Core units, 55 installed Core-only close tests and 9 dashboard tests passed. 58 routes passed the non-editable installed CLI audit with 262 matching source files. New modules covered 603/607 statements and 133/138 branches. Ruff passed. Private 2x2 journal and price adapter checks passed. Coordinator replayed through the Usage SQLite journal with synthetic proof, lost response, lookup and repeated recovery. One send for each case. Root 18,000,000 ms, child 3,600,000 ms. Four independently pinned exports verified and altered manifests were rejected. No live qualification or board activation claimed.
- 2026-12-16T20:43:08.448Z **In review** — Hosted validation passed. Tested merge `a38593b4900192fddc1d7dc7b5ea134a97115918` from `ea38ac97c852d55b192f2d24fa0d00e0a1542971` and `b68b9d1a11454206c83298af5d8fb4f41afa3dca`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49897228096)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49897228336)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49897228100)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49897228123)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49897228107)
- [tia](https://github.com/kburson/aitm/actions/runs/49897228381)
- [history](https://github.com/kburson/aitm/actions/runs/49897228010)
- [viewer](https://github.com/kburson/aitm/actions/runs/49897228098)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49897228174)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49897228450)

2026-12-16T20:47:13.614Z · [Independent Claude review](reviews/claude-b68b9d1a1145.md) · [receipt](reviews/claude-b68b9d1a1145.json) · **FAIL** on `b68b9d1a11454206c83298af5d8fb4f41afa3dca` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

- 2026-12-16T20:47:22.238Z **Dev** — Resolve pre-send dispositions, recovery of amended evidence and dimension-specific coverage. Add positive post-merge rerun and independently pinned controls.
- 2026-12-16T20:55:50.196Z **Test** — Replacement [PR #1223](https://github.com/kburson/aitm/pull/1223) into trunk. Head `e2cf77b8d013e61d70a8570857d5875a895d3844`, tree `5f37bbd9f3b7489ea9ed77d2c743fd9204d889d8`, base `ea38ac97c852d55b192f2d24fa0d00e0a1542971`. Corrected pre-send disposition checks, separately authenticated gap recovery and independent billing. Require confirmed absence, serialized lookup and idempotent sending. Verify post-closure rerun, reversion and guarded legacy writer. 4,712 Core units, 73 installed close cases, 58-route audit and 10 dashboard cases passed. New modules covered 665/670 statements and 138/144 branches. The coordinator confirmed timing stays partial and independent billed/token evidence stays complete without terminal timing checkpoints at both endpoint types.
- 2026-12-16T20:58:18.243Z **Dev** — Hosted [inventory race](https://github.com/kburson/aitm/actions/runs/49902744150/job/153794056491) in test_native_inventory_rejects_raced_membership_and_replaced_inode. Same pre-existing Usage metadata inventory error as #1203. Isolated retry passed.
- 2026-12-16T20:58:22.241Z **Test** — Repeat the affected workflow on the unchanged revision. Retain original failure.
- 2026-12-16T21:08:03.107Z **In review** — Hosted validation passed. Tested merge `cd60b9f16de09d7d1371baf5a6e1209a8562dfa7` from `ea38ac97c852d55b192f2d24fa0d00e0a1542971` and `e2cf77b8d013e61d70a8570857d5875a895d3844`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49902744150)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49902743980)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49902744098)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49902744298)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49902744124)
- [tia](https://github.com/kburson/aitm/actions/runs/49902743979)
- [history](https://github.com/kburson/aitm/actions/runs/49902743931)
- [viewer](https://github.com/kburson/aitm/actions/runs/49902743990)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49902743956)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49902743927)

2026-12-16T21:14:33.888Z · [Independent Claude review](reviews/claude-e2cf77b8d013.md) · [receipt](reviews/claude-e2cf77b8d013.json) · **PASS** on `e2cf77b8d013e61d70a8570857d5875a895d3844` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

Qualification must report separate timing and provider cutoffs. Conservative holds can occur on roster gaps even with clock endpoints, or when an unsent frozen intent loses authority. No live activation until resolved or explicitly qualified.
- 2026-12-16T21:20:31.234Z **Done** — Trunk dff49a53ee15022f213ae160bc7c1841fce10970 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T21:20:26Z. [Delivery record](../retro/delivery.md).
