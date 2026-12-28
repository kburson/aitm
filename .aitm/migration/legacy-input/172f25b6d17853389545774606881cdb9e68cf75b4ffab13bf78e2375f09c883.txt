---
schema: "aitm.story/v0"
id: 517
title: "[TIA package] Expose installed selector and advisory command"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1173"
issue: "https://github.com/kburson/aitm/issues/517"
parent: 492
children: []
blocking: [518]
blocked-by: [505, 516]
created: "2026-11-27T04:49:21Z"
updated: "2026-12-14T14:41:11Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "TIA3"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [TIA package] Expose installed selector and advisory command

**GitHub issue:** [#517](https://github.com/kburson/aitm/issues/517)

## Current scope and parent

Parent: #492. Core coordination: #2. State: Done.

Consume Core C95's typed selection contract using a compatible fixture. Prove enabled selection and disabled or missing baseline behavior with no authority over the required hosted verifier.

**Estimate:** 3.5 implementation agent-hours including verification and review. **Blocked by:** #505, #516.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Delivery record

[Checklist](plan/delivery-checklist.md)

[Linked PR #1173](https://github.com/kburson/aitm/pull/1173) · [Delivery and Agent Cost](retro/delivery.md)
