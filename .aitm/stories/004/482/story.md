---
schema: "aitm.story/v0"
id: 482
title: "[Epic] Core — Source review, delivery and sign-off evidence"
kind: "epic"
state: dev
issue: "https://github.com/kburson/aitm/issues/482"
parent: 1
children: [45, 46, 47, 48, 49, 77]
blocking: []
blocked-by: [8, 13, 31, 35, 500, 504, 505]
created: "2026-11-27T04:48:49Z"
updated: "2026-11-28T21:13:54Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 21.5, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP13"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-11-28-planning-admission.md", "plan/2026-11-28-dev-admission.md"], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP13","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Epic] Core — Source review, delivery and sign-off evidence

**GitHub issue:** [#482](https://github.com/kburson/aitm/issues/482)

## Scope

Bind review to exact source, verify target mutation and recover the sign-off inputs.

Parent: #1. Core coordination: #2. State: Dev.

## Delivery

Integration owner: #48. Require verified sibling deliveries #77, #45, #46, #47, #49, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #13, #31, #35, #500, #504, #505.

## Children

- #77 · C73 · 3 h
- #45 · C38 · 4 h
- #46 · C39 · 3.5 h
- #47 · C40 · 3 h
- #48 · C41 · 4 h
- #49 · C42 · 4 h

Estimate: **21.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **130** · **P1/Feature** · **21.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP13**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).
