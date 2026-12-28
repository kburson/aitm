---
schema: "aitm.story/v0"
id: 473
title: "[Epic] Core — Extension contracts and owned ingress"
kind: "epic"
state: "done"
issue: "https://github.com/kburson/aitm/issues/473"
parent: 1
children: [14, 15, 28, 233, 498, 499]
blocking: []
blocked-by: [8, 13]
created: "2026-11-27T04:48:40Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 21.5, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP04"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP04","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
rank: 50
---

# [Epic] Core — Extension contracts and owned ingress

**GitHub issue:** [#473](https://github.com/kburson/aitm/issues/473)

## Scope

Exercise an installed-interface fixture for safe provider and activity records; validate ownership and keep unsupported activity unqualified.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #15. Require verified sibling deliveries #14, #28, #233, #498, #499, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #13.

## Children

- #14 · C13 · 4 h
- #15 · C14 · 3.5 h
- #28 · C23 · 3.5 h
- #233 · C80 · 3.5 h
- #498 · C90 · 3.5 h
- #499 · C92 · 3.5 h

Estimate: **21.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/Feature** · **21.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP04**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[Linked PR #549](https://github.com/kburson/aitm/pull/549) · [Verified delivery, sign-off and Agent Cost](retro/2026-11-27-delivery.md).
