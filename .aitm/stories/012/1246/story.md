---
schema: "aitm.story/v0"
id: 1246
title: "[Adoption] Connect governed GitHub housekeeping and external drift detection"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1246"
parent: 1243
children: []
blocking: [1248]
created: "2026-12-18T00:29:09Z"
updated: "2026-12-18T04:32:39.316Z"
estimate: {"agent-hours": 12, "size": "XL", "scope": "preliminary implementation"}
priority: "P1"
origin: ".aitm/stories/012/1243/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1244]
last-branch: "planning"
---

# [Adoption] Connect governed GitHub housekeeping and external drift detection

Parent #1243 · P1 · Rank 30 · XL · Preliminary 12 implementation agent-hours. Prioritize before the next delivery wave.

Connect installed Core to live GitHub observations and narrowly authorized housekeeping operations for kburson/aitm and Project 24.

Blocked by #1244.

## Acceptance criteria

- [x] Bind actor, repository, issue, project, item and field identities. Exercise complete pagination, conditional changes, lost replies, stale versions and manual fallback.
- [x] Compare the last confirmed baseline with planning and GitHub. Warn and offer restore, adopt or defer. Require explicit authorization, fresh comparison and readback. Never infer completion from external closure.
- [x] Prove approved live reads and safe reconciliation on isolated resources. Keep governed PR operations behind #1176 and do not broaden the disposable host.
- [x] Fence existing Blocked-By automation during ownership transfer. Preserve both sides of a discrepancy until a scoped operator decision.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)
