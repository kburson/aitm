---
schema: "aitm.story/v0"
id: 1281
title: "M05.7 · Verify shared planning protection before writes"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1281"
parent: 1274
children: []
blocking: []
created: "2026-12-19T06:43:39Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1280]
last-branch: "planning"
---

# M05.7 · Verify shared planning protection before writes

Parent #1274 · P2 · Rank 70 · M · 4 agent-hours

Requires #1280. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Complete a local story into its parent then default with no network. Show the board through Core reads. Deny a hosted requirement without evidence.

**Implementation area** — store/remote.py and cli/doctor.py

## Acceptance

- [ ] Verify remote identity and enforceable protection using a controlled refusal test on disposable resources. Refuse missing, stale or inconclusive authority. Local-only operation stays independent.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
