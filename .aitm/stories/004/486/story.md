---
schema: "aitm.story/v0"
id: 486
title: "[Epic] Core — Legacy adoption and workflow cutover"
kind: "epic"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1073"
issue: "https://github.com/kburson/aitm/issues/486"
parent: 1
children: [53, 54, 55, 56, 78, 510]
blocking: []
blocked-by: [8, 13, 23, 35, 81, 500, 502, 504, 508]
created: "2026-11-27T04:48:53Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 21.0, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP17"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-planning-admission.md", "plan/2026-12-08-planning-admission.json", "plan/2026-12-08-dev-admission.md", "plan/2026-12-08-dev-admission.json", "plan/2026-12-08-aggregate-test-admission.json", "plan/2026-12-08-pr-1073-composition.json", "plan/2026-12-08-pr-1073-actual-corpus.json", "plan/2026-12-08-review-admission.json", "plan/2026-12-08-pr-1073-hosted.json", "plan/2026-12-08-pr-1073-verifier-review.json"], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP17","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
rank: 180
---

# [Epic] Core — Legacy adoption and workflow cutover

**GitHub issue:** [#486](https://github.com/kburson/aitm/issues/486)

## Scope

Preview and replay typed legacy migration and configured-workflow cutover in fresh clones.

Parent: #1. Core coordination: #2. State: Dev.

## Delivery

Integration owner: #56. Require verified sibling deliveries #78, #53, #54, #55, #510, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #13, #23, #35, #81, #500, #502, #504, #508.

## Children

- #78 · C77 · 2.5 h
- #53 · C46 · 4 h
- #54 · C47 · 3 h
- #55 · C48 · 3.5 h
- #56 · C51 · 4 h
- #510 · C98 · 4 h

Estimate: **21 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **170** · **P1/Feature** · **21 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP17**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).
