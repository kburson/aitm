---
schema: "aitm.story/v0"
id: 491
title: "[Epic] Core — Core packaging and release qualification"
kind: "epic"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1140"
issue: "https://github.com/kburson/aitm/issues/491"
parent: 1
children: [68, 69, 70, 71, 72, 1158]
blocking: []
blocked-by: [8, 23, 56, 58, 62, 66, 81, 505]
created: "2026-11-27T04:48:57Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 15.5, "size": "Feature"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "EP22"}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":1,"design_sources":[1,2],"scope_entry":"EP22","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
rank: 230
---

# [Epic] Core — Core packaging and release qualification

**GitHub issue:** [#491](https://github.com/kburson/aitm/issues/491)

## Scope

Land package, workflows and checker incrementally; separately qualify the exact released wheel. The release check follows the source landing.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #71. Require verified sibling deliveries #68, #69, #70, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Release qualification #72 runs after the source landing. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #23, #56, #58, #62, #66, #81, #505.

## Children

- #68 · C52 · 3 h
- #69 · C59 · 3 h
- #70 · C53 · 3.5 h
- #71 · C69 · 3.5 h
- #72 · C60 · 2.5 h

Estimate: **15.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **220** · **P1/Feature** · **15.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP22**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Current release scope

#1146 is an open optimization follow-up outside EP22. #71 admits the three exact sibling deliveries #68, #69 and #70. The 20.5-hour earlier forecast included four hours of #1146 work and will be reassessed after C52 pickup. [Owner-approved measured gate](plan/2026-12-10-approved-measured-read-gate.md)

## Current delivery checkpoint

Dev. The measured-gate amendment and the first-child JIT are independently reviewed. Native ordinary admission returned no holds. #68 had already entered Test when the parent checkpoint was reconciled, and its original dates remain in the delivery evidence. #69 admission follows verified #68 delivery. [Delivery plan](plan/2026-12-10-delivery.md) · [Approved gate](plan/2026-12-10-approved-measured-read-gate.md)

## Laptop timing remediation

[#1158](../../011/1158/story.md) is the sixth child and precedes #69. #71 requires its exact delivery alongside #68, #69 and #70. The new leaf adds three estimated agent-hours to the 15.5-hour original decomposition.

## Current private scope

The owner selected private qualification on December 12 and deferred public distribution. The [amended design and plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/72/plan/2026-12-12-72-private-qualification.md) supersedes all earlier public release gates for #72 and #491. Ordinary source and planning delivery continue.

## Private delivery complete

[Sign-off and agent cost](retro/2026-12-13-491-delivery.md) · [Linked PR](https://github.com/kburson/aitm/pull/1140) · [Qualification PR](https://github.com/kburson/aitm/pull/1165)
