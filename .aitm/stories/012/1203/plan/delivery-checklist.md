# Delivery checklist for #1203

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T17:18:44.492Z **Planning** — Verified #1202 on trunk. Retain S and 3.5 agent-hours for roster, handoff evidence and controlled tests. Core roster and associated unit tests only. No dependency on #1201.
- 2026-12-16T17:18:46.526Z **Dev** — Dedicated metrics1203 actor and isolated codex/1203-metrics checkout from 038a875c4. Target trunk through a separate PR. No native holds.
- 2026-12-16T17:34:57.891Z **Test** — [[Metrics 04] Track worker assignments, handoffs and releases](https://github.com/kburson/aitm/pull/1219) into trunk. Head `13a0ecb0302119b2d1fcd7152222d496f0d358c3`, tree `9807966442687567bf75682ac937d1c953fa98f0`, base `cf36a1947a35a6170ce10829436348cdbac5a610`. Reconstruct actor assignments, handoff receipts, occupied intervals and separate engagement, waits and unclassified gaps. Test replay, conflicting ownership and reassignment with controlled clocks.
Local TDD red to green, 36 focused tests. 200 metrics tests passed before integration of #1201. Roster module covered 200/200 statements and 62/62 branches. Ruff lint and formatting passed. After merging trunk, full Core unit tests passed. The implementation consumes a single effective revision. #1207 must join authenticated revisions.
- 2026-12-16T17:40:40.096Z **Dev** — Hosted [Usage failure](https://github.com/kburson/aitm/actions/runs/49860921112/job/153645173348) in test_native_inventory_rejects_raced_membership_and_replaced_inode with Metadata inventory file changed. Pre-existing intermittent monitor failure reproduced outside changed Core code. Isolated retry passed.
- 2026-12-16T17:40:43.827Z **Test** — Rerun complete affected CI workflow on unchanged roster commit. Preserve original failure.
- 2026-12-16T17:48:21.651Z **In review** — Hosted validation passed. Tested merge `d10eb9a253d3216a325de1cfed34835c2cf7dea7` from `cf36a1947a35a6170ce10829436348cdbac5a610` and `13a0ecb0302119b2d1fcd7152222d496f0d358c3`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49860921112)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49860920966)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49860920923)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49860921085)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49860920899)
- [tia](https://github.com/kburson/aitm/actions/runs/49860920962)
- [history](https://github.com/kburson/aitm/actions/runs/49860920947)
- [viewer](https://github.com/kburson/aitm/actions/runs/49860920922)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49860921090)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49860920935)

2026-12-16T17:52:07.429Z · [Independent Claude review](reviews/claude-13a0ecb03021.md) · [receipt](reviews/claude-13a0ecb03021.json) · **PASS** on `13a0ecb0302119b2d1fcd7152222d496f0d358c3` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

#1207 must join revisions and retain unaffected dimensions when a roster is incomplete. #1205 must reconcile idle and unknown occupancy across assignments. Identity fields travel as a pair for worker activity.
- 2026-12-16T17:59:26.780Z **Done** — Trunk 7b38980b7d39aea278f59d60becf2874c8524a04 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T17:59:21Z. [Delivery record](../retro/delivery.md).
