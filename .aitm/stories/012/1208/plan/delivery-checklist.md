# Delivery checklist for #1208

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T21:20:45.039Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Publish controlled v2 delivery, effort and cost projections with exclusive ownership, safe rollback and independent readback.
- 2026-12-16T21:20:48.711Z **Dev** — Dedicated metrics1208 actor in isolated codex/1208-metrics worktree from dff49a53ee15022f213ae160bc7c1841fce10970, separate PR to trunk. No native holds.
- 2026-12-16T21:26:17.068Z **Test** — [[Metrics 09] Project delivery hours and agent effort to the backlog](https://github.com/kburson/aitm/pull/1224) into trunk. Head `e28386f461e24577fcb4d6e74d1b13e1c78bd9c9`, tree `9b17b808ae2b9facce18e4346b542132cffa92a1`, base `dff49a53ee15022f213ae160bc7c1841fce10970`. Publish controlled v2 delivery, effort and cost projections with exclusive ownership, safe rollback and independent readback.
[Mapping and controlled reconciliation](projection.md). 101 source tests and separate dashboard suite of 137 tests plus 103 subtests passed. Installed legacy 66 cases plus explicit unsupported check and 24 candidate cases passed. Projection coverage 144/144 statements and 54/54 branches. Ruff passed. Controlled simulated restarts only.
