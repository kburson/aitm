---
schema: "aitm.story/v0"
id: 1380
kind: "epic"
issue: "https://github.com/kburson/aitm/issues/1380"
created: "2026-12-21T07:20:43Z"
last-branch: "planning"
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/delivery.md"], "attachments": []}
expansions: []
trips: []
title: "[Epic] Production metrics publication and Viewer parity"
state: "ready-for-plan"
parent: 1
rank: 465
children: [1384, 1385, 1386, 257, 1387, 259]
blocked-by: [1171, 1313, 1331]
updated: "2026-12-21T07:22:12Z"
estimate: {"agent-hours": 22.5, "size": "Epic", "scope": "sum of children"}
blocking: [1381, 1388]
---

# [Epic] Production metrics publication and Viewer parity

Parent #1 · Rank 465 within parent · 22.5 estimated agent-hours · P2

Direct prerequisites — #1171, #1313, #1331. Parent admission also applies.

## Scope and acceptance

Accept only when live, independently read measurements reconcile to the same authorized report in both a controlled board and hosted Viewer. Preserve every #257 and #259 criterion including historical controls and the #1199 handoffs. Keep the supported path, destination, currency, measurement scope and privacy approval explicit. No automatic Project 24 schema migration or live write authority.

## Delivery order

- #1384 · Bind measurement fields and publication authority · Rank 10 · 3.5h
- #1385 · Publish with a durable receipt journal · Rank 20 · 4h
- #1386 · Verify recovery and independent observation · Rank 30 · 4h
- #257 · [M6 V11] Qualify timing replay and board-to-view parity · Rank 60 · 3.5h
- #1387 · Bind provider evidence to a verified bill · Rank 62 · 4h
- #259 · [M6 V12] Qualify priced Cost replay and board-to-view parity · Rank 65 · 3.5h

Stop if the live target cannot provide #1208 guarantees. Require verified billing at the matching cutoff, independently observed readback and timing that survives missing price. Field changes, publication and receipt collection require separate authority.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)


[Independent review and issue bindings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/reviews/2026-12-21-viewer-delivery.md)
