# Delivery checklist for #1204

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T17:59:33.219Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Validate prospective strategy revisions before dispatch and classify evidenced assignment activity, handoffs and drift.
- 2026-12-16T17:59:35.420Z **Dev** — Dedicated metrics1204 actor in isolated codex/1204-metrics worktree from 7b38980b7d39aea278f59d60becf2874c8524a04, separate PR to trunk. No native holds.
- 2026-12-16T18:05:16.282Z **Test** — [[Metrics 05] Declare execution strategy and verify story attribution](https://github.com/kburson/aitm/pull/1220) into trunk. Head `2a5eac677b89e89ae23f10ef5b209bc6b1c03189`, tree `2ca1355c943e95569ddafdf07c411b9776945d5e`, base `7b38980b7d39aea278f59d60becf2874c8524a04`. Validate prospective strategy revisions before dispatch and classify evidenced assignment activity, handoffs and drift.
Local results include 4,598 Core unit tests and 13 focused strategy cases. New code covered 147/147 lines and 71/72 branches. Core Ruff lint and formatting passed. Worker started the wider suite before adding the last test assertion. The same-actor single checkout fixture with one evidenced assignment holds the five unsupported children.
- 2026-12-16T18:15:03.215Z **In review** — Hosted validation passed. Tested merge `d784981369739eaf246541470bcf573214f951a4` from `7b38980b7d39aea278f59d60becf2874c8524a04` and `2a5eac677b89e89ae23f10ef5b209bc6b1c03189`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49867258534)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49867259257)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49867258464)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49867258539)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49867258535)
- [tia](https://github.com/kburson/aitm/actions/runs/49867259337)
- [history](https://github.com/kburson/aitm/actions/runs/49867258485)
- [viewer](https://github.com/kburson/aitm/actions/runs/49867258291)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49867258496)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49867258544)

2026-12-16T18:17:35.505Z · [Independent Claude review](reviews/claude-2a5eac677b89.md) · [receipt](reviews/claude-2a5eac677b89.json) · **FAIL** on `2a5eac677b89e89ae23f10ef5b209bc6b1c03189` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

- 2026-12-16T18:17:41.839Z **Dev** — Resolve shared checkout eligibility and verified handoff across revisions. Recheck pins and scope.
- 2026-12-16T18:35:27.709Z **Test** — Replacement [PR #1220](https://github.com/kburson/aitm/pull/1220) into trunk. Head `31da6199d5477e503dff7967d833c13def6af555`, tree `814d23f59120b240e8df3fc93823c11517d30bd3`, base `bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7`. Integrated #1205. Single-actor shared checkout now holds all consumers under full and partial evidence. Validate predecessor receipts against historical pins. Test prospective changes, scoped descendants, causal ties and shared gate declarations. The 23 strategy tests cover all 182 statements and 90 branches. Full refreshed Core units passed.
- 2026-12-16T18:49:15.700Z **In review** — Hosted validation passed. Tested merge `3f047dbaff7264d40f130f520c82a049e9849555` from `bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7` and `31da6199d5477e503dff7967d833c13def6af555`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49873664325)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49873664137)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49873664148)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49873663969)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49873663623)
- [tia](https://github.com/kburson/aitm/actions/runs/49873663862)
- [history](https://github.com/kburson/aitm/actions/runs/49873663739)
- [viewer](https://github.com/kburson/aitm/actions/runs/49873663716)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49873664302)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49873663629)

2026-12-16T18:52:59.684Z · [Independent Claude review](reviews/claude-31da6199d547.md) · [receipt](reviews/claude-31da6199d547.json) · **FAIL** on `31da6199d5477e503dff7967d833c13def6af555` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

- 2026-12-16T18:53:11.553Z **Dev** — PAUSED at two independent reviews. Candidate 31da6199d failed prospective revision dispatch and retry dependency checks. Require roster interoperability proof. No additional review authorized.
- 2026-12-16T19:19:56.233Z **Dev** — Resume on 31da6199d after owner authorized one additional Claude review. Align roster and strategy retry validation for matching story and role, exercise the authenticated roster path and verify prospective dispatch at the effective boundary.
- 2026-12-16T19:23:09.678Z **Test** — Replacement [PR #1220](https://github.com/kburson/aitm/pull/1220) into trunk. Head `bf99c195543ed2322940019ea7a128b015d636c8`, tree `12ce2cd80e07f3a37b2ce8907f821cfe2fcf928a`, base `bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7`. Use the plan effective at dispatch. Share retry checks across roster and dispatch. Require matching story, role and a different attempt. Exercise authenticated roster, late release, causal ties and isolated versus shared checkout receipts. See [158 coordinator checks](replay.md). All passed, along with 66 focused tests, all 4,639 Core units and Ruff. Targeted coverage 394/394 statements and 158/158 branches. The older installed run is separate from this commit.
- 2026-12-16T19:25:37.393Z **Dev** — Hosted [inventory race](https://github.com/kburson/aitm/actions/runs/49883668871/job/153725726945) in test_native_inventory_rejects_raced_membership_and_replaced_inode. Same pre-existing Usage test and metadata inventory error as #1203. Isolated retry passed, no changes to this subsystem.
- 2026-12-16T19:25:41.199Z **Test** — Repeat the affected workflow on unchanged bf99c1955. Retain original failure.
- 2026-12-16T19:34:16.745Z **In review** — Hosted validation passed. Tested merge `13c9e0c7e983f03abf83999e55dc04356c7b2457` from `bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7` and `bf99c195543ed2322940019ea7a128b015d636c8`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49883668871)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49883669118)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49883668999)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49883668907)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49883669053)
- [tia](https://github.com/kburson/aitm/actions/runs/49883669177)
- [history](https://github.com/kburson/aitm/actions/runs/49883669005)
- [viewer](https://github.com/kburson/aitm/actions/runs/49883668933)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49883669033)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49883669115)

2026-12-16T19:38:03.786Z · [Independent Claude review](reviews/claude-bf99c195543e.md) · [receipt](reviews/claude-bf99c195543e.json) · **PASS** on `bf99c195543ed2322940019ea7a128b015d636c8` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

#1207 must authenticate cross-revision roster edges and pin metadata before use, normalize developer roles, deduplicate byte-identical receipts and check observed shared gates. Classification alone cannot prove these host obligations.
- 2026-12-16T19:44:10.041Z **Done** — Trunk f0ef06ed3959de557d4f419bfdea2dd3849c7682 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T19:44:05Z. [Delivery record](../retro/delivery.md).
