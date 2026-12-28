---
{
  "blocked-by": [
    15,
    23,
    500
  ],
  "blocking": [],
  "children": [
    24,
    25,
    26,
    27,
    74
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-476.json",
    "draft.md",
    "plan/2026-11-27-ep07-composition.json",
    "plan/2026-11-27-pickup.md",
    "plan/2026-11-27-pr-567-e9877537-verifier.json",
    "plan/2026-11-27-pr-567-postmerge-verifier.json",
    "plan/2026-11-27-pr-567-premerge-verifier.json",
    "plan/2026-11-27-pr-567-source-sar-r1.md",
    "plan/2026-11-27-pr-567-source-sar.md",
    "plan/2026-11-27-pr-567-verification.md",
    "retro/2026-11-27-delivery.md"
  ],
  "id": 476,
  "issue": "https://github.com/kburson/aitm/issues/476",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/476/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Intake, numbering and graduation",
  "trips": []
}
---

# [Epic] Core — Intake, numbering and graduation

[Issue](https://github.com/kburson/aitm/issues/476)

**GitHub issue:** [#476](https://github.com/kburson/aitm/issues/476)

## Scope

Graduate a numbered Backlog story with a declared delivery target and zero remote work resources.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #27. Require verified sibling deliveries #24, #74, #25, #26, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #23, #500.

## Children

- #24 · C19 · 2.5 h
- #74 · C74 · 3.5 h
- #25 · C20 · 4 h
- #26 · C22 · 4 h
- #27 · C21 · 4 h

Estimate: **18 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **70** · **P1/Feature** · **18 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP07**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

[#567 exact hosted qualification before SAR](plan/2026-11-27-pr-567-verification.md).

[Native Linked PR #567](https://github.com/kburson/aitm/pull/567) · [Delivery sign-off and Agent Cost](retro/2026-11-27-delivery.md).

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
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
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

