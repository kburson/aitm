---
schema: "aitm.story/v0"
id: 1359
title: "Local 3 · Keep private evidence separate and safe to replay"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1359"
parent: 1356
rank: 30
children: []
blocking: [1360]
created: "2026-12-20T00:33:34Z"
updated: "2026-12-20T00:34:50Z"
estimate: {"agent-hours": 3, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1358]
last-branch: "planning"
---

# Local 3 · Keep private evidence separate and safe to replay

Give a local check a durable attempt identity without creating workflow state.

**Draft for owner review.** Backlog only. No implementation authorization. Parent #1356 · P2 · 3 preliminary agent-hours. Requires #1358.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [ ] Store versioned evidence outside the checkout, keyed to the resolved story, execution cycle and operation.
- [ ] Exercise duplicate, conflict, interruption and concurrent writer cases. Hold incomplete attempts and lost history.
- [ ] Keep receipts private and preserve unknown cost and partial Actual. No automatic synchronization or credit.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
