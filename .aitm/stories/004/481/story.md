---
{
  "blocked-by": [
    15,
    31,
    500
  ],
  "blocking": [],
  "children": [
    42,
    43,
    44,
    505
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-481.json",
    "draft.md",
    "plan/2026-11-28-manual-admission.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-600-branch-gates.json",
    "plan/2026-11-28-pr-600-composition.json",
    "plan/2026-11-28-pr-600-delivery.json",
    "plan/2026-11-28-pr-600-hosted.json",
    "plan/2026-11-28-pr-600-linux-composed-proof.txt",
    "plan/2026-11-28-pr-600-macos-composed-proof.txt",
    "plan/2026-11-28-pr-600-premerge-verifier.json",
    "plan/2026-11-28-pr-600-source-sar.json",
    "plan/2026-11-28-pr-600-source-sar.md",
    "plan/2026-11-28-pr-600-trunk-push.json",
    "plan/2026-11-28-pr-600-verifier-before-readiness.json",
    "retro/2026-11-28-481-delivery.md"
  ],
  "id": 481,
  "issue": "https://github.com/kburson/aitm/issues/481",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/481/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Managed local verification",
  "trips": []
}
---

# [Epic] Core — Managed local verification

[Issue](https://github.com/kburson/aitm/issues/481)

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

