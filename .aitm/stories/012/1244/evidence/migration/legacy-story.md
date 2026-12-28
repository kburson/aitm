---
schema: "aitm.story/v0"
id: 1244
title: "[Adoption] Install and qualify a reversible private AITM build"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1244"
parent: 1243
children: []
blocking: [1245, 1246, 1247]
created: "2026-12-18T00:29:07Z"
updated: "2026-12-18T03:03:27.115Z"
estimate: {"agent-hours": 3, "size": "S", "scope": "preliminary implementation"}
priority: "P1"
origin: ".aitm/stories/012/1243/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Adoption] Install and qualify a reversible private AITM build

Parent #1243 · P1 · Rank 10 · S · Preliminary 3 implementation agent-hours. Prioritize before the next delivery wave.

Establish the exact Core, GitHub provider and supporting tools used by AITM without disrupting Usage data or existing sessions.

## Acceptance criteria

- [x] Record source commit, wheel hashes, interpreter and prior launchers. Stage a side-by-side private environment.
- [x] Prove discovery and placement of all fourteen IDs, clean CLI startup and unchanged Usage data. Exercise failed installation and restoration.
- [x] Supply a repeatable rebuild and requalification command for the final candidate. No live cutover.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)
