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
updated: "2026-12-20T05:00:35Z"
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

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [ ] Use a private versioned store outside Git. Require an injected temporary root for every test. Prove tests cannot resolve the operator’s journal or enrollment.
- [ ] Claim repository, issue, project, cycle and check once. Concurrent or interrupted reservations must never silently rerun. Hold uncertain attempts, conflicting payloads, lost history and receipts copied to another cycle.
- [ ] Return replay for an identical completed check without a second launch or credit. Preserve the original result, including failure. Verification is read-only.
- [ ] Keep receipts private and preserve unknown cost and partial Actual. No automatic synchronization or credit.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
