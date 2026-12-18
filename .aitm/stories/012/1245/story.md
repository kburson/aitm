---
schema: "aitm.story/v0"
id: 1245
title: "[Adoption] Reconcile legacy planning history and rehearse migration"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1245"
parent: 1243
children: []
blocking: [1248]
created: "2026-12-18T00:29:08Z"
updated: "2026-12-18T03:29:41.718Z"
estimate: {"agent-hours": 10, "size": "XL", "scope": "preliminary implementation"}
priority: "P1"
origin: ".aitm/stories/012/1243/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1244]
last-branch: "planning"
---

# [Adoption] Reconcile legacy planning history and rehearse migration

Parent #1243 · P1 · Rank 20 · XL · Preliminary 10 implementation agent-hours. Prioritize before the next delivery wave.

Prepare a reproducible, reversible adoption of the planning branch using the qualified build.

Blocked by #1244.

## Acceptance criteria

- [x] Refresh the exact-tip inventory. Reconcile cutover and issuance findings separately against original evidence, including new bootstrap events.
- [x] Record unresolved decisions, authorized deviations and provenance. Preserve ambiguous history without inventing approvals, measurements or native completion.
- [x] Rehearse prepare, apply, readback, conflict and recovery in a disposable clone. Regenerate on drift. Keep live planning unchanged during rehearsal.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)
