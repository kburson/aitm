---
schema: "aitm.story/v0"
id: 1247
title: "[Adoption] Bind Project 24 fields, evidence sources and outcome policies"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1247"
parent: 1243
children: []
blocking: [1248]
created: "2026-12-18T00:29:10Z"
updated: "2026-12-18T03:41:17.986Z"
estimate: {"agent-hours": 6, "size": "L", "scope": "preliminary implementation"}
priority: "P1"
origin: ".aitm/stories/012/1243/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1244]
last-branch: "planning"
---

# [Adoption] Bind Project 24 fields, evidence sources and outcome policies

Parent #1243 · P1 · Rank 40 · L · Preliminary 6 implementation agent-hours. Prioritize before the next delivery wave.

Supply trusted expectations for all fourteen checks and document how to resolve evidence gaps.

Blocked by #1244.

## Acceptance criteria

- [x] Verify all seven Disposition names and IDs through the REST field definition. Cover empty GraphQL options, missing and duplicate mappings, and nonterminal choices.
- [x] Bind native PR evidence, sizing revisions, timing, approved coverage, cost series, signer and retrospective, dependency graph and child proof. Unknown cost remains blank with reason and exclusion.
- [x] Test shared allocation, overflow, reopened children and conflicts. Keep planning declarations separate from active projections.
- [x] Validate BLOCKED, Delivered, Discarded, Duplicate, Replaced, Incorporated and Deferred. Confirm both the issue-backed field definition and explicitly requested item values.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)
