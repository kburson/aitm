---
schema: "aitm.story/v0"
id: 483
title: "[Epic] Core — Durable actions and installed extension composition"
kind: "epic"
state: done
issue: "https://github.com/kburson/aitm/issues/483"
parent: 1
children: [50, 58, 63, 64]
blocking: []
blocked-by: [8, 15, 23, 27, 31, 48, 500, 504, 505]
created: "2026-11-27T04:48:50Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/.codex/worktrees/ep483-planning/trunk"
estimate: {"agent-hours": 14.5, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP14"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-11-29-planning-admission.md", "plan/2026-11-29-dev-admission.md"], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP14","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
rank: 150
---

# [Epic] Core — Durable actions and installed extension composition

**GitHub issue:** [#483](https://github.com/kburson/aitm/issues/483)

## Scope

Replay a retained action from a second clone; prove installed extension enablement and epic required-scope reconciliation.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #58. Require verified sibling deliveries #50, #63, #64, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #15, #23, #27, #31, #48, #500, #504, #505.

## Children

- #50 · C43 · 4 h
- #63 · C62 · 4 h
- #64 · C63 · 3.5 h
- #58 · C64 · 3 h

Estimate: **14.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **140** · **P1/Feature** · **14.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP14**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## EP14 delivery

[Native Linked PR #616](https://github.com/kburson/aitm/pull/616) · [Coordinator sign-off and native history](retro/2026-11-30-483-delivery.md).
