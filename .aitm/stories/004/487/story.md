---
{
  "blocked-by": [
    15,
    23,
    27,
    31,
    35,
    48,
    56,
    58,
    81,
    500,
    502,
    504,
    505
  ],
  "blocking": [],
  "children": [
    51,
    52,
    57,
    65,
    66,
    67,
    1082,
    1083,
    1084,
    1085,
    1089,
    1090,
    1091,
    1097,
    1098,
    1099,
    1100,
    1101,
    1102,
    1103,
    1104,
    1113,
    1114,
    1121
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/2026-12-08-c49-installed-local-assessment.md",
    "plan/2026-12-08-delivery-plan.md",
    "plan/2026-12-08-local-lifecycle-prerequisites.json",
    "plan/2026-12-08-local-lifecycle-prerequisites.md",
    "plan/2026-12-08-native-admission.json",
    "plan/2026-12-08-pr-1080-composition.json",
    "plan/2026-12-08-pr-1080-hosted.json",
    "plan/2026-12-08-pr-1080-local.json",
    "plan/2026-12-08-pr-1080-native-final.json",
    "plan/2026-12-08-pr-1080-packet-coverage.json",
    "plan/2026-12-08-pr-1080-source.md",
    "plan/2026-12-08-pr-1080-verifier-premerge.json",
    "plan/2026-12-08-pr-1080-verifier-review.json",
    "plan/2026-12-08-reservation.json",
    "plan/2026-12-08-spike-prerequisites.json",
    "plan/2026-12-08-spike-prerequisites.md",
    "plan/2026-12-08-upstream.json",
    "plan/2026-12-09-aggregate-review-prerequisites.json",
    "plan/2026-12-09-aggregate-review-prerequisites.md",
    "plan/2026-12-09-cli-compatibility-prerequisites.json",
    "plan/2026-12-09-cli-compatibility-prerequisites.md",
    "plan/2026-12-09-pr-1080-patch-application.json",
    "plan/2026-12-09-pr-1080-source-adjudication-transport.json",
    "plan/2026-12-09-pr-1080-source-adjudication.md",
    "plan/2026-12-09-pr-1080-source-dispositions.md",
    "plan/2026-12-09-pr-1080-synthesis-transport.json",
    "plan/2026-12-09-recovery-prerequisites.json",
    "plan/2026-12-09-recovery-prerequisites.md",
    "plan/2026-12-09-sizing-reconciliation.md",
    "retro/2026-12-08-487-agent-cost.md",
    "retro/2026-12-08-487-delivery.md",
    "retro/2026-12-08-487-grok-usage.json",
    "retro/2026-12-08-487-landing.json",
    "retro/2026-12-08-487-native-completion.json"
  ],
  "id": 487,
  "issue": "https://github.com/kburson/aitm/issues/487",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/487/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Installed local lifecycle and evidence",
  "trips": []
}
---

# [Epic] Core — Installed local lifecycle and evidence

[Issue](https://github.com/kburson/aitm/issues/487)

**GitHub issue:** [#487](https://github.com/kburson/aitm/issues/487)

## Scope

Run the local CLI through delivery for each accepted kind and audit the available route and replay surface.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #66. Require verified sibling deliveries #51, #52, #57, #65, #67, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #23, #27, #31, #35, #48, #56, #58, #81, #500, #502, #504, #505.

## Children

- #51 · C44 · 3 h
- #52 · C45 · 3 h
- #57 · C61 · 3 h
- #65 · C49 · 4 h
- #67 · C68 · 3 h
- #66 · C67 · 3 h

Estimate: **43.9 implementation agent-hours**. The accepted six leaves remain 19 h. Recovery prerequisites #1097–#1104 add 24.9 h. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **180** · **P1/Feature** · **19 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP18**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Authorized Spike prerequisite split

[Scope, linkage and delivery order](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md).

## Local lifecycle prerequisites

The owner approved three separately reviewed repairs for the installed ordinary C49 qualification. [Approved scope and verified graph](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-08-local-lifecycle-prerequisites.md)

## Recovery prerequisite estimates — 2026-12-09

The owner kept all eight recovery stories. Their hours are now part of this epic estimate.

| Story | Agent-hours | Size | Basis |
| --- | --- | --- | --- |
| #1097 | 3.9 | S | Accepted plan |
| #1098 | 3 | S | Ready-for-plan leaf estimate |
| #1099 | 3 | S | Ready-for-plan leaf estimate |
| #1100 | 3 | S | Ready-for-plan leaf estimate |
| #1101 | 3 | S | Ready-for-plan leaf estimate |
| #1102 | 3 | S | Ready-for-plan leaf estimate |
| #1103 | 3 | S | Ready-for-plan leaf estimate |
| #1104 | 3 | S | Ready-for-plan leaf estimate |

The original six leaves stay at 19 h. These eight add 24.9 h. The current epic estimate is **43.9 h**. Spike prerequisites #1082–#1085 and local prerequisites #1089–#1091 have no separate hour line in this update. JIT on #1098–#1104 replaces the 3 h figure when an accepted plan will not fit in four hours. #1097 remains 3.9 h from its accepted plan. None of these figures is measured actual time.

[Scope and delivery order](plan/2026-12-09-recovery-prerequisites.md)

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

