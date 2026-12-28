---
schema: "aitm.story/v0"
id: 1388
kind: "story"
issue: "https://github.com/kburson/aitm/issues/1388"
created: "2026-12-21T07:20:58Z"
last-branch: "planning"
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
title: "Decide whether to distribute the Viewer"
state: "backlog"
parent: 1381
rank: 10
children: []
blocked-by: [1171, 1380]
updated: "2026-12-21T07:22:12Z"
estimate: {"agent-hours": 2, "size": "S", "scope": "preliminary implementation"}
blocking: [260]
---

# Decide whether to distribute the Viewer

Parent #1381 · Rank 10 within parent · 2 estimated agent-hours · P3

Direct prerequisites — #1380, #1171. Parent admission also applies.

## Acceptance criteria

- [ ] Recheck master #1, supported platforms, pinned releases, maintenance owner, audience, public tutorial, channel, costs, recovery and alternatives. Record an explicit owner decision with scope. No response means hold.
- [ ] If declined, retain private instructions, retire #260 with authorized non-delivery evidence and no publication. Resolve #1381 as a documented decision with that exception, never a shipped release. If approved, separately authorize the exact artifacts and route. #260 retains all original installation, fallback, tutorial and digest criteria. Close #1381 only after verifying the chosen outcome. Master milestone ownership stays unchanged.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)
