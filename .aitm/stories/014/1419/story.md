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
    "plan/2026-12-23-1419-landing.md",
    "plan/cases.py.txt",
    "plan/delivery-checklist.md",
    "plan/findings.md",
    "plan/observed.txt",
    "plan/reviews/landing.md",
    "retro/close.md"
  ],
  "id": 1419,
  "issue": "https://github.com/kburson/aitm/issues/1419",
  "kind": "spike",
  "origin": ".aitm/stories/014/1419/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Can one local writer bind the designated PR and order stop requests?",
  "trips": []
}
---

# [Spike] Can one local writer bind the designated PR and order stop requests?

[Issue](https://github.com/kburson/aitm/issues/1419)

Independent investigation for #1176 following #1412 · P1 · S · Two-hour ceiling

- [x] Use local synthetic inputs to test equivalent PRs, including an independent actor between final read and conditional write. Distinguish cooperative agent rules from actual host enforcement.
- [x] Order stop before and during dispatch. Simulate process loss and restart. Verify stale pins and unresolved effects fail closed.
- [x] Record reproducible evidence, limitations and a recommendation. Report before any live trial. No hosted test resources, product code, activation or production changes.

Delivery status · Done · [Signed research, cleanup and Agent Cost](https://github.com/kburson/aitm/blob/16682ad76552a37d330299057b7967ef35178770/.aitm/stories/014/1419/retro/close.md). Local serialization alone is insufficient against an outside writer. No live activation.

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

