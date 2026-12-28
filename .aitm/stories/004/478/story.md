---
{
  "blocked-by": [
    8,
    13,
    15,
    27,
    35,
    500
  ],
  "blocking": [],
  "children": [
    36,
    75,
    501,
    502
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-478.json",
    "draft.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-579-branch-gates.json",
    "plan/2026-11-28-pr-579-composed-proof.json",
    "plan/2026-11-28-pr-579-delivery.json",
    "plan/2026-11-28-pr-579-ep09-composition.json",
    "plan/2026-11-28-pr-579-hosted.json",
    "plan/2026-11-28-pr-579-native-link.json",
    "plan/2026-11-28-pr-579-postmerge-verifier.json",
    "plan/2026-11-28-pr-579-premerge-verifier.json",
    "plan/2026-11-28-pr-579-readiness.json",
    "plan/2026-11-28-pr-579-source-sar.json",
    "plan/2026-11-28-pr-579-source-sar.md",
    "plan/2026-11-28-pr-579-verification.md",
    "plan/2026-11-28-pr-579-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 478,
  "issue": "https://github.com/kburson/aitm/issues/478",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/478/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Planning and pickup evidence",
  "trips": []
}
---

# [Epic] Core — Planning and pickup evidence

[Issue](https://github.com/kburson/aitm/issues/478)

**GitHub issue:** [#478](https://github.com/kburson/aitm/issues/478)

## Scope

Verify all three planning bases and the peer-review boundary for material child-JIT changes.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #502. Require verified sibling deliveries #36, #75, #501, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #13, #15, #27, #35, #500.

## Children

- #36 · C27 · 3.5 h
- #75 · C72 · 4 h
- #501 · C93 · 3.5 h
- #502 · C94 · 4 h

Estimate: **15 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **90** · **P1/Feature** · **15 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP09**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).


## Verified delivery

[Scoped JIT](plan/2026-11-28-pickup.md) · [Coordinator sign-off and Agent Cost](retro/2026-11-28-delivery.md) · [Native Linked PR #579](https://github.com/kburson/aitm/pull/579).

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

