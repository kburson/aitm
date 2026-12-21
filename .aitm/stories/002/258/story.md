---
schema: "aitm.story/v0"
id: 258
title: "[M6 V10] Qualify real-data GitHub Pages hosting and issue links"
kind: "story"
state: "refine"
issue: "https://github.com/kburson/aitm/issues/258"
parent: 1171
rank: 50
children: []
blocking: [257, 259, 260, 1241]
blocked-by: [256]
created: "2026-11-12T00:33:02Z"
updated: "2026-12-21T07:04:03Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V10] Qualify real-data GitHub Pages hosting and issue links

[GitHub issue #258](https://github.com/kburson/aitm/issues/258) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v10-258)

Proposed implementation estimate **3.5 agent-hours**. Internal predecessors: #256.

Delivered M2 hosted issue-link contract, authorized GitHub Pages audience/route and current refresh target. Board parity remains V11 and V12.

## Synthetic checkpoint and remaining scope

[PR #1378](https://github.com/kburson/aitm/pull/1378) corrected issue links. [PR #1379](https://github.com/kburson/aitm/pull/1379) added the [synthetic Viewer](https://kburson.github.io/aitm/viewer/). Both passed independent source review, CI and trusted verification before merge. [Two hosted runs](https://github.com/kburson/aitm/actions/runs/50744578279) reproduced the same synthetic release with keyboard, freshness and digest checks. All 481 previous coverage paths were preserved.

The original board state omitted this work. Refinement now covers the remaining real-data scope, field and link approval, changed-snapshot refresh, last-good recovery and live readback. The 3.5 agent-hour estimate is historical and requires reassessment. No retrospective workflow transitions, delivery hours or billing totals are inferred. No real publication is authorized by this record.

## Acceptance criteria

- [ ] Publish only the approved view to the authorized GitHub Pages route for approved public data. Prove allowlisted data, link authority, permissions and authorized browser readback for the published pin and digest. For a restricted audience, qualify an authenticated route after a reviewed routing decision. An alternate formal public target requires a reviewed change to the M6 scope.
- [ ] Exercise recurring or dispatched refresh, stale indicators, last-known-good recovery and independent verification of origins and alternate access routes.
- [ ] Qualify on the approved scope; verify restricted or public policy as applicable and keep the local viewer available.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Original deferral before synthetic qualification

[Parent #1171](../../011/1171/story.md) supersedes the original parent. Keep private builds. No deployment or public distribution is authorized. #260 is the last, optional decision.
