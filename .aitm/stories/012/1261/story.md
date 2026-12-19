---
schema: "aitm.story/v0"
id: 1261
title: "M03.1 · Resolve the committed release manifest"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1261"
parent: 1260
children: []
blocking: [1262]
created: "2026-12-19T06:42:00Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# M03.1 · Resolve the committed release manifest

Parent #1260 · P2 · Rank 10 · M · 4 agent-hours

Requires Parent admission. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Run two worktrees and a second project on two builds. Reject an untrusted artifact and leave both pins intact.

**Implementation area** — store/installation.py and new releases/manifest.py

## Acceptance

- [ ] Resolve exact release and schema through registered default ref or confirmed clone. Bind a stable repository registration ID across worktrees. Test local-only authority at its committed ref without a remote or network. Reject ambiguous roots, stale tips and edits.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
