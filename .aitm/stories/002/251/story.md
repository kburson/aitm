---
schema: "aitm.story/v0"
id: 251
title: "[M6 V04] Show story progress, hierarchy and detail"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1172"
issue: "https://github.com/kburson/aitm/issues/251"
parent: 247
children: []
blocking: [252, 253, 254, 255]
blocked-by: [250]
created: "2026-11-12T00:32:57Z"
updated: "2026-12-14T05:25:09Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V04] Show story progress, hierarchy and detail

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #251](https://github.com/kburson/aitm/issues/251) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v04-251)

Proposed implementation estimate **3.5 agent-hours**. Internal predecessors: #250.

Released Core story and hierarchy export through V03.

## Original acceptance criteria

- Render a board-style progress view, state and parent/child navigation from the exported story graph. Support project/epic, lifecycle and coverage filters. Distinguish a current local index view from a hosted snapshot and expose its freshness.
- Use an explicit empty, partial, orphaned or held view when ancestry or source evidence is missing. Filter and navigate consistently at desktop and narrow widths.
- Prove linked story identity, no leakage through excluded descendants, readable details, accessible keyboard navigation and no state changes from the viewer.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Private pickup

[Accepted local and CI plan](../247/plan/2026-12-13-local/README.md). Use private #72. No deployment. V09 verifies synthetic CI and local recovery only.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.
