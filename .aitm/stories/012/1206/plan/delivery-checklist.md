# Delivery checklist for #1206

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T17:59:40.867Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Normalize provider usage and reconcile invocation coverage, rates, reported charges and attributable billed amounts.
- 2026-12-16T17:59:42.918Z **Dev** — Dedicated metrics1206 actor in isolated codex/1206-metrics worktree from 7b38980b7d39aea278f59d60becf2874c8524a04, separate PR to trunk. No native holds.

Initial branch 91e064595 passed 47 targeted tests with all 291 statements and 100 branches covered, 55 installed Agent Cost cases, Ruff and all 3,360 Darwin catalog entries. A broader development Usage run reported 3,353 passed, one skip, two errors and two failures. Three recovered on retry. A native watch timeout also occurred on baseline 7b38980b7. No live provider actions. Trusted host pins must independently bind expected invocation digests and attributable receipts.
- 2026-12-16T19:39:11.892Z **Test** — [[Metrics 07] Reconcile agent usage, pricing and billed cost by assignment](https://github.com/kburson/aitm/pull/1222) into trunk. Head `c02937a6662c6fdbdd66b401309a687f3d9c5218`, tree `bce8706fd2aa810cb2be23f8c32b48d938bf9219`, base `f0ef06ed3959de557d4f419bfdea2dd3849c7682`. Normalize provider usage and reconcile invocation coverage, rates, reported charges and attributable billed amounts.
Refreshed on trunk after #1205 and #1204. Coordinator reran the 21 Usage invocation and 26 Agent Cost pricing cases on the combined checkout. All 47 passed.
- 2026-12-16T19:41:58.446Z **Dev** — Agent Cost installed qualification [failed collection](https://github.com/kburson/aitm/actions/runs/49887011249/job/153737558054). The pinned legacy Core has no metrics module. Preserve the pinned legacy package while testing v2 capability.
