# Delivery checklist for #1203

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T17:18:44.492Z **Planning** — Verified #1202 on trunk. Retain S and 3.5 agent-hours for roster, handoff evidence and controlled tests. Core roster and associated unit tests only. No dependency on #1201.
- 2026-12-16T17:18:46.526Z **Dev** — Dedicated metrics1203 actor and isolated codex/1203-metrics checkout from 038a875c4. Target trunk through a separate PR. No native holds.
- 2026-12-16T17:34:57.891Z **Test** — [[Metrics 04] Track worker assignments, handoffs and releases](https://github.com/kburson/aitm/pull/1219) into trunk. Head `13a0ecb0302119b2d1fcd7152222d496f0d358c3`, tree `9807966442687567bf75682ac937d1c953fa98f0`, base `cf36a1947a35a6170ce10829436348cdbac5a610`. Reconstruct actor assignments, handoff receipts, occupied intervals and separate engagement, waits and unclassified gaps. Test replay, conflicting ownership and reassignment with controlled clocks.
Local TDD red to green, 36 focused tests. 200 metrics tests passed before integration of #1201. Roster module covered 200/200 statements and 62/62 branches. Ruff lint and formatting passed. After merging trunk, full Core unit tests passed. The implementation consumes a single effective revision. #1207 must join authenticated revisions.
