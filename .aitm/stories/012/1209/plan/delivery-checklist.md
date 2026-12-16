# Delivery checklist for #1209

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T21:20:50.492Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Render a private metrics timeline from an authenticated report and show gaps, team effort and elapsed duration separately.
- 2026-12-16T21:20:52.712Z **Dev** — Dedicated metrics1209 actor in isolated codex/1209-metrics worktree from dff49a53ee15022f213ae160bc7c1841fce10970, separate PR to trunk. No native holds.
- 2026-12-16T21:41:00.294Z **Test** — [[Metrics 10] Show elapsed time, agent activity and cost in the local viewer](https://github.com/kburson/aitm/pull/1225) into trunk. Head `f7003a8304269434d4b96d4127ae66301f5bafbc`, tree `40744140ba3431218cc0730be4fad836878cac3c`, base `dff49a53ee15022f213ae160bc7c1841fce10970`. Render a private metrics timeline from an authenticated report and show gaps, team effort and elapsed duration separately.
54 current Core viewer tests and 51 installed tests plus 21 subtests passed. Reader covered every statement and branch. 22 web tests passed and repeat builds matched. Worker compared 113 measures across four private synthetic reports. Coordinator verified historical preview and keyboard demo in Chrome using installed wheels and the pinned Node version.
- 2026-12-16T21:42:22.885Z **Dev** — Hosted [file checks](https://github.com/kburson/aitm/actions/runs/49911770939/job/153826628433) flagged three direct filesystem calls in metrics_read.attach. Use the established filesystem boundary.

Correction 642605b7e routes all three inputs through Core regular non-symlink reads. Local guard, tracked files, 57 current-Core tests, 51 installed tests, 22 web tests, build and historical plus demo Chrome smoke checks passed.
