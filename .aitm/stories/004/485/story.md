---
{
  "blocked-by": [
    15,
    27,
    58,
    81,
    500,
    502,
    504
  ],
  "blocking": [],
  "children": [
    234,
    235,
    236,
    237,
    508,
    509
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/2026-12-08-aggregate-retry-review-admission.json",
    "plan/2026-12-08-aggregate-retry-review-admission.md",
    "plan/2026-12-08-aggregate-return-admission.json",
    "plan/2026-12-08-aggregate-return.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-planning-admission.md",
    "plan/2026-12-08-pr-1064-composition.json",
    "plan/2026-12-08-pr-1064-composition.md",
    "plan/2026-12-08-pr-1064-coverage-gate.json",
    "plan/2026-12-08-pr-1064-disposition.md",
    "plan/2026-12-08-pr-1064-first-source-sar.json",
    "plan/2026-12-08-pr-1064-first-verdict.json",
    "plan/2026-12-08-pr-1064-first-verdict.md",
    "plan/2026-12-08-pr-1064-hosted.json",
    "plan/2026-12-08-pr-1064-landing.json",
    "plan/2026-12-08-pr-1064-local-core.json",
    "plan/2026-12-08-pr-1064-merged.json",
    "plan/2026-12-08-pr-1064-premerge-readback.json",
    "plan/2026-12-08-pr-1064-source-sar.json",
    "plan/2026-12-08-pr-1064-source-sar.md",
    "plan/2026-12-08-pr-1064-trunk-ci.json",
    "plan/2026-12-08-pr-1064-trunk-delivery.md",
    "plan/2026-12-08-pr-1064-trunk-landing.json",
    "plan/2026-12-08-pr-1064-verifier-premerge.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-review-admission.md",
    "retro/2026-12-08-485-agent-cost.md",
    "retro/2026-12-08-485-delivery.md",
    "retro/2026-12-08-485-native-completion.json",
    "retro/Epic-aggregate-metrics.md"
  ],
  "id": 485,
  "issue": "https://github.com/kburson/aitm/issues/485",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/485/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Managed branch and draft resources",
  "trips": []
}
---

# [Epic] Core — Managed branch and draft resources

[Issue](https://github.com/kburson/aitm/issues/485)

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

