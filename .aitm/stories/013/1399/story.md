---
schema: "aitm.story/v0"
id: 1399
title: "[Defect] Recover child reconciliation during v0 migration"
kind: "defect"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1399"
parent: 1
rank: 346
priority: "P1"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-22T13:35:43Z"
updated: "2026-12-22T15:38:06Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1249"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/investigation.md", "plan/repair.md", "plan/delivery-checklist.md", "plan/experiment.md", "plan/2026-12-22-1399-migration-history.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Recover child reconciliation during v0 migration

Parent #1 · P1 · Rank 346 · Defect from #1249 · 4 agent-hours · M

Installed Core at 5a2b0f789 against planning 19272643b rejects core.children.reconciled at #1171 line 5 and #1380 and #1381 line 6. Three required events prevent cutover across 795 stories. The separate 52 unresolved plan sources affect issuance.

- [x] Reproduce with isolated fixtures first. Validate replacement membership, reciprocal parents, removed edges, order, replay and malformed or conflicting records. Keep unknown required events blocking.
- [x] Rehearse against a fresh immutable copy of the real history. Preserve original bytes and active relationships. Classify every issuance hold with provenance and prevent unqualified issuance. Reconcile the existing #1 parent differences including #614 and #1141.
- [x] Demonstrate a reproducible prediction, restart and restoration with zero unresolved cutover blockers. Never rewrite shared history.

[Original acceptance](https://github.com/kburson/aitm/blob/19272643b/.aitm/stories/012/1243/design/self-adoption.md) · [Pilot evidence](https://github.com/kburson/aitm/blob/9f67dbd71/.aitm/stories/012/1249/retro/operator-card.md)

Delivery status · Done · [PR #1407](https://github.com/kburson/aitm/pull/1407) delivered to trunk at 58655ed3bdb9499cfa3958d0132235abc8853944. [Signed verification and Agent Cost](https://github.com/kburson/aitm/blob/4ca99639e068452bcd7a2a11d097f05f3add3486/.aitm/stories/013/1399/retro/close.md). Live self-adoption remains gated by #1402.
