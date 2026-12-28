---
schema: "aitm.story/v0"
id: 1264
title: "M03.4 · Dispatch the matching binary from a minimal launcher"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1264"
parent: 1260
children: []
blocking: [1265]
created: "2026-12-19T06:42:21Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1263]
last-branch: "planning"
---

# M03.4 · Dispatch the matching binary from a minimal launcher

Parent #1260 · P2 · Rank 40 · M · 4 agent-hours

Requires #1263. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Run two worktrees and a second project on two builds. Reject an untrusted artifact and leave both pins intact.

**Implementation area** — new packages/aitm-launcher

## Acceptance

- [ ] Use a dependency-light reader for the same manifest contract. Dispatch only a verified absolute path. Test a linked planning worktree and a poisoned PATH.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
