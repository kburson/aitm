# Delivery checklist for #1206

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T17:59:40.867Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Normalize provider usage and reconcile invocation coverage, rates, reported charges and attributable billed amounts.
- 2026-12-16T17:59:42.918Z **Dev** — Dedicated metrics1206 actor in isolated codex/1206-metrics worktree from 7b38980b7d39aea278f59d60becf2874c8524a04, separate PR to trunk. No native holds.

Initial branch 91e064595 passed 47 targeted tests with all 291 statements and 100 branches covered, 55 installed Agent Cost cases, Ruff and all 3,360 Darwin catalog entries. A broader development Usage run reported 3,353 passed, one skip, two errors and two failures. Three recovered on retry. A native watch timeout also occurred on baseline 7b38980b7. No live provider actions. Trusted host pins must independently bind expected invocation digests and attributable receipts.
