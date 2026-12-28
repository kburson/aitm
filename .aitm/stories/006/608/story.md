---
{
  "blocked-by": [
    21,
    42
  ],
  "blocking": [
    45
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/ep13-native-activity-1-608.json",
    "attachments/timing/epic-1-native-recovery-20261129-608.json",
    "draft.md",
    "plan/2026-11-29-dev-admission.md",
    "plan/2026-11-29-planning-admission.md",
    "plan/2026-11-29-pr-609-branch-gates.json",
    "plan/2026-11-29-pr-609-delivery.json",
    "plan/2026-11-29-pr-609-first-source-sar.json",
    "plan/2026-11-29-pr-609-first-source-sar.md",
    "plan/2026-11-29-pr-609-hosted.json",
    "plan/2026-11-29-pr-609-premerge-verifier.json",
    "plan/2026-11-29-pr-609-readiness.json",
    "plan/2026-11-29-pr-609-replay-rework.md",
    "plan/2026-11-29-pr-609-source-sar.json",
    "plan/2026-11-29-pr-609-source-sar.md",
    "plan/2026-11-29-pr-609-verifier-before-readiness.json",
    "retro/2026-11-29-608-delivery.md"
  ],
  "id": 608,
  "issue": "https://github.com/kburson/aitm/issues/608",
  "kind": "story",
  "origin": ".aitm/stories/006/608/events.jsonl#L1",
  "parent": 482,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Retain binding and capture evidence for source review",
  "trips": []
}
---

# [Core] Retain binding and capture evidence for source review

[Issue](https://github.com/kburson/aitm/issues/608)

Discovered work under #482 at rank 15, P1/S, estimated at 4.0 implementation agent-hours. Depends on #21 and #42 and blocks #45. Target the EP13 integration branch. [Accepted amendment and proof budget](https://github.com/kburson/aitm/blob/bffb4c403185d0c098887c263ec232866b4284dc/.aitm/stories/004/482/plan/2026-11-28-ep13-discovered-prerequisite-amendment.md).

Current native status is Done. Parent Dev and the separate #608 Planning checkpoint were verified before Dev.

## Delivery

[Native Linked PR #609](https://github.com/kburson/aitm/pull/609) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-29-608-delivery.md).

<details><summary>State history</summary>

```json
[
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

