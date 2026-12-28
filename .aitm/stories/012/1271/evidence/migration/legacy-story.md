---
schema: "aitm.story/v0"
id: 1271
title: "M04.4 · Maintain agent discovery references"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1271"
parent: 1267
children: []
blocking: [1272]
created: "2026-12-19T06:42:53Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1270]
last-branch: "planning"
---

# M04.4 · Maintain agent discovery references

Parent #1267 · P2 · Rank 40 · M · 4 agent-hours

Requires #1270. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Open a clean clone with no tools. Discover instructions, request consent and run hooks with the pinned release. No CLI knowledge required. Restore customized files after a failed setup.

**Implementation area** — setup/bootstrap.py

## Acceptance

- [ ] Generate canonical README and bounded references for supported conventions. Test repeated setup, conflicting blocks and unsupported client manual discovery. Confirm cloned metadata cannot run commands.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
