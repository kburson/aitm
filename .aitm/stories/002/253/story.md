---
schema: "aitm.story/v0"
id: 253
title: "[M6 V06] Show workflow flow history"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1172"
issue: "https://github.com/kburson/aitm/issues/253"
parent: 247
children: []
blocking: [256]
blocked-by: [251]
created: "2026-11-12T00:32:58Z"
updated: "2026-12-14T05:25:09Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V06] Show workflow flow history

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #253](https://github.com/kburson/aitm/issues/253) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v06-253)

Proposed implementation estimate **3 agent-hours**. Internal predecessors: #251.

Released workflow and event export with pinned source scope.

## Original acceptance criteria

- Show cumulative flow, cycle time per state, lead time, transition paths and loopbacks for the selected project and period.
- Distinguish open intervals, phase changes, rework, missing events and scope exclusions. Do not infer duration or state from unverified timing.
- Prove deterministic ordering, open and completed paths, multiple attempts, empty results and missing history.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Private pickup

[Accepted local and CI plan](../247/plan/2026-12-13-local/README.md). Use private #72. No deployment. V09 verifies synthetic CI and local recovery only.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.
