---
schema: "aitm.story/v0"
id: 492
title: "[Epic] TIA package"
kind: "epic"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1173"
issue: "https://github.com/kburson/aitm/issues/492"
parent: 1
children: [515, 516, 517, 518]
blocking: []
blocked-by: []
created: "2026-11-27T04:48:58Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 15.0, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "TIA"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
rank: 250
---

# [Epic] TIA package

**GitHub issue:** [#492](https://github.com/kburson/aitm/issues/492)

## Scope

Deliver the independently installable and versioned TIA package. Preserve the separate Core release path and exact source/wheel receipts.

Parent: #1. Core coordination: #2. State: Done.

## Delivery

Integration owner: #518. Require verified sibling deliveries #515, #516, #517, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: None.

## Children

- #515 · TIA1 · 4 h
- #516 · TIA2 · 4 h
- #517 · TIA3 · 3.5 h
- #518 · TIA4 · 3.5 h

Estimate: **15 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Delivery record

[Checklist](plan/delivery-checklist.md)

[Linked PR #1173](https://github.com/kburson/aitm/pull/1173) · [Delivery and Agent Cost](retro/delivery.md)
