---
schema: "aitm.story/v0"
id: 1248
title: "[Adoption] Commit default and user TOML and gate native Done on all 14 guards"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1248"
parent: 1243
children: []
blocking: [1249]
created: "2026-12-18T00:29:10Z"
updated: "2026-12-18T04:59:29.090Z"
estimate: {"agent-hours": 8, "size": "L", "scope": "preliminary implementation"}
priority: "P1"
origin: ".aitm/stories/012/1243/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1245, 1246, 1247]
last-branch: "planning"
---

# [Adoption] Commit default and user TOML and gate native Done on all 14 guards

Parent #1243 · P1 · Rank 50 · L · Preliminary 8 implementation agent-hours. Prioritize before the next delivery wave.

Make AITM’s configuration a reusable example with deterministic committed overrides.

Blocked by #1245, #1246, #1247.

## Acceptance criteria

- [x] Commit both root files. Select aitm.user.toml before aitm.default.toml by presence, with no layering. Fail closed on invalid selection and preserve legacy installations.
- [x] Use the same pinned resolver for setup, migration, verification, policy changes, recovery and replay. Validate all fourteen checks in both AITM profiles.
- [x] Wire pre-close evidence and signoff, preserve native relationships without auto-close, and verify publication plus audit. Rehearse with live cutover disabled.
- [x] Treat aitm.user.toml as a full replacement for aitm.default.toml. Reject an invalid override. Ignore uncommitted edits. Test adding and removing the override, including legacy proof replay.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)
