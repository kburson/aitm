---
schema: "aitm.story/v0"
id: 515
title: "[TIA package] Extract portable input and inventory configuration"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1173"
issue: "https://github.com/kburson/aitm/issues/515"
parent: 492
children: []
blocking: [516]
blocked-by: []
created: "2026-11-27T04:49:19Z"
updated: "2026-12-14T14:41:11Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "TIA1"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [TIA package] Extract portable input and inventory configuration

**GitHub issue:** [#515](https://github.com/kburson/aitm/issues/515)

## Current scope and parent

Parent: #492. Core coordination: #2. State: Done.

Extract the selector from AITM-specific paths and pytest assumptions. Exercise two distinct repository layouts against pinned tree and inventory inputs.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** None.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Delivery record

[Checklist](plan/delivery-checklist.md)

[Linked PR #1173](https://github.com/kburson/aitm/pull/1173) · [Delivery and Agent Cost](retro/delivery.md)
