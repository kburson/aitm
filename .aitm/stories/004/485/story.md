---
schema: "aitm.story/v0"
id: 485
title: "[Epic] Core — Managed branch and draft resources"
kind: "epic"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1064"
issue: "https://github.com/kburson/aitm/issues/485"
parent: 1
children: [234, 235, 236, 237, 508, 509]
blocking: []
blocked-by: [15, 27, 58, 81, 500, 502, 504]
created: "2026-11-27T04:48:52Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 22.0, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP16"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-planning-admission.md", "plan/2026-12-08-planning-admission.json", "plan/2026-12-08-dev-admission.md", "plan/2026-12-08-dev-admission.json", "plan/2026-12-08-review-admission.md", "plan/2026-12-08-review-admission.json", "plan/2026-12-08-aggregate-return.md", "plan/2026-12-08-aggregate-return-admission.json", "plan/2026-12-08-aggregate-retry-review-admission.md", "plan/2026-12-08-aggregate-retry-review-admission.json"], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP16","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
rank: 170
---

# [Epic] Core — Managed branch and draft resources

**GitHub issue:** [#485](https://github.com/kburson/aitm/issues/485)

## Scope

Prove authorized pickup and integration-owner resource preparation, including loss of acknowledgment and absent parent.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #508. Require verified sibling deliveries #234, #235, #236, #237, #509, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #27, #58, #81, #500, #502, #504.

## Children

- #234 · C81 · 4 h
- #235 · C82 · 3 h
- #236 · C84 · 3.5 h
- #237 · C83 · 4 h
- #508 · C96 · 4 h
- #509 · C97 · 3.5 h

Estimate: **22 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **160** · **P1/Feature** · **22 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP16**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Planning admission — 2026-12-08

[Planning admission and delivery sequence](plan/2026-12-08-planning-admission.md).

## Dev admission — 2026-12-08

[Dev admission and reservation](plan/2026-12-08-dev-admission.md).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-admission.md) · [Native readback](plan/2026-12-08-review-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-aggregate-return.md) · [Native readback](plan/2026-12-08-aggregate-return-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-aggregate-retry-review-admission.md) · [Native readback](plan/2026-12-08-aggregate-retry-review-admission.json).

## Verified delivery — 2026-12-08

[Delivery evidence](retro/2026-12-08-485-delivery.md) · [Agent Cost](retro/2026-12-08-485-agent-cost.md).
