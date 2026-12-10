---
schema: "aitm.story/v0"
id: 490
title: "[Epic] Core — Installed hosted delivery composition"
kind: "epic"
state: review
issue: "https://github.com/kburson/aitm/issues/490"
parent: 1
children: [240, 242, 1136, 513, 514]
blocking: []
blocked-by: [15, 66, 81, 508, 512]
created: "2026-11-27T04:48:56Z"
updated: "2026-12-10T12:47:25Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 15.5, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP21"}
files: {"draft":"draft.md","events":"events.jsonl","design":[],"plan":["plan/2026-12-10-delivery.md","plan/2026-12-10-upstream.json","plan/2026-12-10-integration-reservation.json","plan/pr-1133-reservation-verifier.json","plan/pr-1133-reservation-core.json","plan/pr-1133-reservation-coverage.json","plan/2026-12-10-phase-prerequisite.md","plan/reviews/2026-12-10-phase-prerequisite-plan-review.md","plan/2026-12-10-phase-prerequisite-native.json","plan/pr-1133-final-composition.json","plan/pr-1133-final-verifier.json","plan/pr-1133-final-core.json","plan/pr-1133-final-coverage.json","plan/reviews/pr-1133-final-source-acceptance.md","plan/reviews/pr-1133-final-source-acceptance.json"],"attachments":[]}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP21","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Epic] Core — Installed hosted delivery composition

**GitHub issue:** [#490](https://github.com/kburson/aitm/issues/490)

## Scope

Drive configured pickup, rework, delivery and resumed closeout through the same installed CLI/MCP dispatcher.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #514. Require verified sibling deliveries #240, #242, #1136, #513, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #66, #81, #508, #512.

## Children

- #240 · C87 · 4 h
- #242 · C89 · 3.5 h
- #1136 · Qualified installed hosted phase ports · 2.5 h
- #513 · C100 · 4 h
- #514 · C101 · 4 h

Current forecast is **18 implementation agent-hours**, including verification and review. The original Refine estimate was **15.5 hours**. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **210** · **P1/Feature** · **15.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP21**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).
