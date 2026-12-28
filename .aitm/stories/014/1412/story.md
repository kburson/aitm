---
{
  "blocked-by": [],
  "blocking": [
    1176,
    1413
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-23-1412-landing.md",
    "plan/delivery-checklist.md",
    "plan/findings.md",
    "plan/reviews/landing.md",
    "retro/close.md"
  ],
  "id": 1412,
  "issue": "https://github.com/kburson/aitm/issues/1412",
  "kind": "spike",
  "origin": ".aitm/stories/014/1412/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Can protected GitHub landing enforce the designated PR at write time?",
  "trips": []
}
---

# [Spike] Can protected GitHub landing enforce the designated PR at write time?

[Issue](https://github.com/kburson/aitm/issues/1412)

Independent investigation for #1176 · P1 · S · Two-hour ceiling

- [x] Repeat #158 and #1405 against one approved disposable public repository with synthetic inputs, separate owner, machine reviewer and Actions. Compare a stable landing to two PRs with identical objects and different review decisions.
- [x] Test moved base, changed head, withdrawn approval, changed CI, stop order and lost reply where the candidate survives. Stop a route on its first disproving counterexample. Distinguish modeled results and actual writes.
- [x] Record limits and recommendation, remove reviewer access, verify private evidence recovery and owner cleanup. No product or production changes.

Delivery status · Done · [Signed research, cleanup and Agent Cost](https://github.com/kburson/aitm/blob/d919a047761edd5c504040b00521dd217ae4234e/.aitm/stories/014/1412/retro/close.md). Designated PR enforcement refuted. No live activation.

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

