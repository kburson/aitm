---
schema: "aitm.story/v0"
id: 1171
title: "[Epic] Hosted Viewer and dependency maps"
kind: epic
state: "review"
issue: https://github.com/kburson/aitm/issues/1171
parent: 1
rank: 345
children: [258, 1382, 1383, 1241]
blocking: [1380, 1381, 1388]
blocked-by: []
created: "2026-12-14T04:11:08Z"
updated: "2026-12-22T04:13:52Z"
last-branch: planning
estimate: {"agent-hours": 14, "size": "Epic", "scope": "sum including synthetic baseline"}
priority: "P3"
origin: ".aitm/stories/002/247/plan/2026-12-13-local/README.md"
files: {"events": "events.jsonl", "design": [], "plan": ["plan/delivery.md"], "attachments": []}
expansions: []
trips: []
---

# [Epic] Hosted Viewer and dependency maps

Parent #1 · Rank 345 within parent · 14 estimated agent-hours · P3

Direct prerequisites — None. Parent admission also applies.

## Scope and acceptance

Keep the epic open in Dev because implementation has landed. Preserve original events, PRs and estimates. Record current administrative reconciliation only. No invented historical phases, clocks, grants or replacement for the epic. Close after all four children are signed off and the same current, authorized hosted release and local fallback pass combined readback. Metrics and distribution move intact to #1380 and #1381.

## Delivery order

- #258 · [M6 V10] Deliver synthetic GitHub Pages hosting and scoped issue links · Rank 50 · 3.5h
- #1382 · Publish the approved real Viewer snapshot · Rank 52 · 4h
- #1383 · Qualify hosted refresh and recovery · Rank 55 · 3.5h
- #1241 · [Viewer] Qualify hosted dependency maps after local delivery and route approval · Rank 140.8 · 3h

Retain the synthetic deployment as the delivered baseline. Require independent acceptance for the changed snapshot, recovery and hosted graph. No live metrics or distribution work here.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)


[Independent review and issue bindings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/reviews/2026-12-21-viewer-delivery.md)

## Combined acceptance

Fresh installed fallback and hosted readback passed. Reviewing delivery evidence for all four children before closure.
