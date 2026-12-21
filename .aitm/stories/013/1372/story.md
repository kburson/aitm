---
schema: "aitm.story/v0"
id: 1372
title: "[Viewer] D5 · Pin private Core and prove D2 projection parity"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1372"
parent: 1240
rank: 341
children: []
blocking: []
created: "2026-12-21T03:28:45Z"
updated: "2026-12-21T03:58:38Z"
estimate: {"agent-hours": 3.75, "size": "M", "scope": "implementation"}
priority: "P3"
origin: ".aitm/stories/012/1240/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Viewer] D5 · Pin private Core and prove D2 projection parity

Part of #1240. Private local only.

- [x] D5 (3.75 h). Pin the approved private Core export and verify the admission contract before UI work. Implement the TypeScript projection through the #250 adapter. Run all shared D2 fixtures, including restricted visibility, directional gaps, cycle holds, gates, reverse disagreements and shortest witnesses. Register Python and TypeScript parity in CI.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)

Delivered by [PR #1376](https://github.com/kburson/aitm/pull/1376) at 655bf31208b8a0a49a3d322c9f0647dc35345724. [Private qualification and signoff](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1240/retro/qualification.md). Partial Actual 0.0569 hours includes waits.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex and review | Unknown | Unknown | Unknown | Unknown | Unknown |

Shared review usage is recorded once on #1240. No per-story token allocation is available.
