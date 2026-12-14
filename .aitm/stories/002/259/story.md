---
schema: "aitm.story/v0"
id: 259
title: "[M6 V12] Qualify priced Cost replay and board-to-view parity"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/259"
parent: 1171
children: []
blocking: [260]
blocked-by: [230, 252, 258]
created: "2026-11-12T00:33:03Z"
updated: "2026-12-14T04:13:53Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V12] Qualify priced Cost replay and board-to-view parity

[GitHub issue #259](https://github.com/kburson/aitm/issues/259) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v12-259)

Proposed implementation estimate **3.5 agent-hours**. Internal predecessors: #252, #258.

Native prerequisites are #252, #258 and live Core Cost receiver qualification #230. #230 uses the delivered #459 producer and awaits Core #51. The M2 Cost field/readback contract and authorized scope remain required.

## Acceptance criteria

- [ ] Verify the pinned pricing report, rate basis, cutoff, scope and independent usage watermark against the same approved viewer and board publication.
- [ ] Prove verified priced subtotal with Partial coverage in the viewer, held board projection for incomplete price, replay, later usage refresh, and no effect on timing.
- [ ] Retain real-data authorized readback and provenance without raw provider evidence in the hosted bundle.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Deferred scope

[Parent #1171](../../011/1171/story.md) supersedes the original parent. Keep private builds. No deployment or public distribution is authorized. #260 is the last, optional decision.
