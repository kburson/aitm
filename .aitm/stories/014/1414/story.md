---
{
  "blocked-by": [
    1413
  ],
  "blocking": [
    1176,
    1415
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-23-1414-provision.md",
    "plan/checks-1417.json",
    "plan/delivery-checklist.md",
    "plan/installed-1417.md",
    "plan/reviews/provision.md",
    "plan/reviews/source-1417.md",
    "plan/verified-1417.json",
    "retro/close.md"
  ],
  "id": 1414,
  "issue": "https://github.com/kburson/aitm/issues/1414",
  "kind": "story",
  "origin": ".aitm/stories/014/1414/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Provision a governed branch and draft PR through the installed provider",
  "trips": []
}
---

# Provision a governed branch and draft PR through the installed provider

[Issue](https://github.com/kburson/aitm/issues/1414)

Parent #1 · P1 · Rank 348.2 · Prerequisite for #1176 · 4 agent-hours · M

- [x] Prove unqualified create refusal first. Require exact authorized branch, base, target, actor and draft identity through the installed lifecycle.
- [x] Exercise branch-only partial success, lost reply and cold restart. Reject name reuse and foreign PR substitution without duplicate effects or destructive cleanup.
- [x] Preserve receipts for #1176. Keep production disabled.

Delivery status · Done · [PR #1417](https://github.com/kburson/aitm/pull/1417) merged. [Signed verification, #1176 handoff and Agent Cost](https://github.com/kburson/aitm/blob/9695d32a4a5757007349f44c334b5d6120d32935/.aitm/stories/014/1414/retro/close.md). Live qualification remains with #1176.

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

