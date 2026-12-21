---
schema: "aitm.story/v0"
id: 1375
title: "[Viewer] D7 · Refresh atomically and qualify installed private maps"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1375"
parent: 1240
rank: 344
children: []
blocking: []
created: "2026-12-21T03:28:53Z"
updated: "2026-12-21T03:38:02Z"
estimate: {"agent-hours": 3.75, "size": "M", "scope": "implementation"}
priority: "P3"
origin: ".aitm/stories/012/1240/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Viewer] D7 · Refresh atomically and qualify installed private maps

Part of #1240. Private local only.

- [ ] D7 (3.75 h). Commit only the latest eligible refresh atomically. Clear every old surface on project or audience change. Test stale and revoked inputs, state-only changes and selection recovery. Qualify the full viewer build, tests, clean private installation, pinned replay and read-only behavior.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)
