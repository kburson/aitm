---
{
  "blocked-by": [
    8,
    23,
    56,
    58,
    62,
    66,
    81,
    505
  ],
  "blocking": [],
  "children": [
    68,
    69,
    70,
    71,
    72,
    1158
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/2026-12-10-approved-measured-read-gate.md",
    "plan/2026-12-10-delivery.md",
    "plan/2026-12-10-installed-read-baseline.json",
    "plan/2026-12-10-integration-reservation.json",
    "plan/2026-12-10-measured-gate-native.json",
    "plan/2026-12-10-performance-amendment-native.json",
    "plan/2026-12-10-performance-replan-disposition.md",
    "plan/2026-12-10-performance-replan-draft.md",
    "plan/2026-12-10-read-path-pickup-draft.md",
    "plan/2026-12-10-read-path-replan.md",
    "plan/2026-12-10-release-scope-options.md",
    "plan/2026-12-10-upstream.json",
    "plan/2026-12-11-491-laptop-remediation.md",
    "plan/reviews/2026-12-10-measured-gate-r1.md",
    "plan/reviews/2026-12-10-measured-gate-r2.md",
    "plan/reviews/2026-12-10-performance-replan-r1.md",
    "plan/reviews/2026-12-10-performance-replan-r2.md",
    "retro/2026-12-13-491-delivery.md"
  ],
  "id": 491,
  "issue": "https://github.com/kburson/aitm/issues/491",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/491/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Core packaging and release qualification",
  "trips": []
}
---

# [Epic] Core — Core packaging and release qualification

[Issue](https://github.com/kburson/aitm/issues/491)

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

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

