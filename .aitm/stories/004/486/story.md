---
{
  "blocked-by": [
    8,
    13,
    23,
    35,
    81,
    500,
    502,
    504,
    508
  ],
  "blocking": [],
  "children": [
    53,
    54,
    55,
    56,
    78,
    510
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/2026-12-08-aggregate-test-admission.json",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-planning-admission.md",
    "plan/2026-12-08-pr-1073-actual-corpus.json",
    "plan/2026-12-08-pr-1073-composition.json",
    "plan/2026-12-08-pr-1073-hosted.json",
    "plan/2026-12-08-pr-1073-native-admission.json",
    "plan/2026-12-08-pr-1073-source-sar.json",
    "plan/2026-12-08-pr-1073-source-sar.md",
    "plan/2026-12-08-pr-1073-verifier-premerge.json",
    "plan/2026-12-08-pr-1073-verifier-review.json",
    "plan/2026-12-08-review-admission.json",
    "retro/2026-12-08-486-agent-cost.md",
    "retro/2026-12-08-486-delivery.md",
    "retro/2026-12-08-486-grok-usage.json",
    "retro/2026-12-08-486-landing.json",
    "retro/2026-12-08-486-native-completion.json"
  ],
  "id": 486,
  "issue": "https://github.com/kburson/aitm/issues/486",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/486/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Legacy adoption and workflow cutover",
  "trips": []
}
---

# [Epic] Core — Legacy adoption and workflow cutover

[Issue](https://github.com/kburson/aitm/issues/486)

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
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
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

