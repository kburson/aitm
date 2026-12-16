# Delivery checklist for #1206

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T17:59:40.867Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Normalize provider usage and reconcile invocation coverage, rates, reported charges and attributable billed amounts.
- 2026-12-16T17:59:42.918Z **Dev** — Dedicated metrics1206 actor in isolated codex/1206-metrics worktree from 7b38980b7d39aea278f59d60becf2874c8524a04, separate PR to trunk. No native holds.

Initial branch 91e064595 passed 47 targeted tests with all 291 statements and 100 branches covered, 55 installed Agent Cost cases, Ruff and all 3,360 Darwin catalog entries. A broader development Usage run reported 3,353 passed, one skip, two errors and two failures. Three recovered on retry. A native watch timeout also occurred on baseline 7b38980b7. No live provider actions. Trusted host pins must independently bind expected invocation digests and attributable receipts.
- 2026-12-16T19:39:11.892Z **Test** — [[Metrics 07] Reconcile agent usage, pricing and billed cost by assignment](https://github.com/kburson/aitm/pull/1222) into trunk. Head `c02937a6662c6fdbdd66b401309a687f3d9c5218`, tree `bce8706fd2aa810cb2be23f8c32b48d938bf9219`, base `f0ef06ed3959de557d4f419bfdea2dd3849c7682`. Normalize provider usage and reconcile invocation coverage, rates, reported charges and attributable billed amounts.
Refreshed on trunk after #1205 and #1204. Coordinator reran the 21 Usage invocation and 26 Agent Cost pricing cases on the combined checkout. All 47 passed.
- 2026-12-16T19:41:58.446Z **Dev** — Agent Cost installed qualification [failed collection](https://github.com/kburson/aitm/actions/runs/49887011249/job/153737558054). The pinned legacy Core has no metrics module. Preserve the pinned legacy package while testing v2 capability.
- 2026-12-16T19:44:33.073Z **Test** — Replacement [PR #1222](https://github.com/kburson/aitm/pull/1222) into trunk. Head `f982b377c05c82e235ae6ee797f8ce0b15737cef`, tree `b4d51f6f516f53448fdd4ccdaf3ac9847b540878`, base `f0ef06ed3959de557d4f419bfdea2dd3849c7682`. Legacy Core installation explicitly declines pricing v2. Separate required invocation uses candidate Core with installed Usage and Cost. All 88 installed qualification tests passed with original dependency pins on f982b377c, plus 47 focused tests and Ruff.
- 2026-12-16T19:58:33.277Z **In review** — Hosted validation passed. Tested merge `9297cbc7a0027cfd78fe6b169db7e97acef313ff` from `f0ef06ed3959de557d4f419bfdea2dd3849c7682` and `f982b377c05c82e235ae6ee797f8ce0b15737cef`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49888124815)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49888125026)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49888124495)
- [Effort fixtures (ubuntu-24.04)](https://github.com/kburson/aitm/actions/runs/49888124911)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49888125139)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49888124764)
- [tia](https://github.com/kburson/aitm/actions/runs/49888124656)
- [history](https://github.com/kburson/aitm/actions/runs/49888124826)
- [viewer](https://github.com/kburson/aitm/actions/runs/49888124576)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49888125080)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49888124821)

2026-12-16T20:02:43.167Z · [Independent Claude review](reviews/claude-f982b377c05c.md) · [receipt](reviews/claude-f982b377c05c.json) · **PASS** on `f982b377c05c82e235ae6ee797f8ce0b15737cef` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

The fourth local Usage failure was the macOS watcher timeout reproduced at baseline. #1207 must preserve timing on quantity failure, provide explicit coverage reasons and avoid summing subset quantities. #1210 must compare provider definitions and existing pricing against independent receipts, holding unsupported semantics.
- 2026-12-16T20:10:10.248Z **Done** — Trunk ea38ac97c852d55b192f2d24fa0d00e0a1542971 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T20:10:04Z. [Delivery record](../retro/delivery.md).
