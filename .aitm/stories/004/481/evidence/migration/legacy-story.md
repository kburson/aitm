---
schema: "aitm.story/v0"
id: 481
title: "[Epic] Core — Managed local verification"
kind: "epic"
state: done
issue: "https://github.com/kburson/aitm/issues/481"
parent: 1
children: [42, 43, 44, 505]
blocking: []
blocked-by: [15, 31, 500]
created: "2026-11-27T04:48:48Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 14.5, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP12"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP12","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
rank: 130
---

# [Epic] Core — Managed local verification

**GitHub issue:** [#481](https://github.com/kburson/aitm/issues/481)

## Scope

Run exact-candidate baseline and selector fixtures in captured and qualified contained environments.

Parent: #1. Core coordination: #2. State: Done.

## Delivery

Integration owner: #505. Require verified sibling deliveries #42, #43, #44, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #31, #500.

## Children

- #42 · C35 · 3.5 h
- #43 · C36 · 3.5 h
- #44 · C37 · 3.5 h
- #505 · C95 · 4 h

Estimate: **14.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **120** · **P1/Feature** · **14.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP12**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Manual admission

[Planning and sequencing correction](plan/2026-11-28-manual-admission.md).

## Verified trunk delivery

[Linked PR #600](https://github.com/kburson/aitm/pull/600) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-28-481-delivery.md).
