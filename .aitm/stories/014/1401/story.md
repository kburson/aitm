---
{
  "blocked-by": [],
  "blocking": [
    1176
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-22-1401-machine-review.md",
    "plan/2026-12-22-1401-public-trial.md",
    "plan/2026-12-22-1401-roles.md",
    "plan/2026-12-23-1401-catalog.md",
    "plan/2026-12-23-1401-ordered.md",
    "plan/checks-1411.json",
    "plan/delivery-checklist.md",
    "plan/hold-1411.json",
    "plan/hosted-preflight.md",
    "plan/installed-1411.md",
    "plan/reviews/ordered.md",
    "plan/reviews/source-1411.md",
    "plan/verified-1411.json",
    "retro/close.md"
  ],
  "id": 1401,
  "issue": "https://github.com/kburson/aitm/issues/1401",
  "kind": "defect",
  "origin": ".aitm/stories/014/1401/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Defect] Restore the missing governed GitHub PR execution path",
  "trips": []
}
---

# [Defect] Restore the missing governed GitHub PR execution path

[Issue](https://github.com/kburson/aitm/issues/1401)

Parent #1 · P1 · Rank 348 · Defect from #1176 · 4 agent-hours · M

At 5a2b0f789 GitHub.publish and perform_managed return unsupported and qualify_ordered returns None. The broker is a fixture. #1176 remains open and owns live qualification. This defect covers the missing implementation and refusal tests.

- [x] Prove refusal first. Bind the installed provider, host policy, actor, operation, current PR, head, base, review, CI and stop state to independent broker authorization. Preserve refusal when any binding or atomic enforcement is unavailable.
- [x] Test authorized and ambiguous operations with controlled doubles, durable restart and independent readback. Exercise the moved-base case from #158. #159 was closed not planned and supplies no qualifying evidence.
- [x] Hand the exact reviewed candidate to #1176. No enabling production writes from this issue. Split at refinement before exceeding the leaf limit.

[Original acceptance](https://github.com/kburson/aitm/blob/19272643b/.aitm/stories/012/1243/design/self-adoption.md) · [Pilot evidence](https://github.com/kburson/aitm/blob/9f67dbd71/.aitm/stories/012/1249/retro/operator-card.md)

Delivery status · Done · [PR #1411](https://github.com/kburson/aitm/pull/1411) merged. [Signed verification, #1176 handoff and Agent Cost](https://github.com/kburson/aitm/blob/aa50cbad6f372f2e509c036d5cd2410681dab584/.aitm/stories/014/1401/retro/close.md). Live qualification remains with #1176.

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

