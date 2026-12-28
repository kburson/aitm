---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/findings.md",
    "plan/reviews/findings.md",
    "retro/close.md"
  ],
  "id": 1405,
  "issue": "https://github.com/kburson/aitm/issues/1405",
  "kind": "spike",
  "origin": ".aitm/stories/014/1405/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] What prevents a moved base or revoked approval from landing a PR?",
  "trips": []
}
---

# [Spike] What prevents a moved base or revoked approval from landing a PR?

[Issue](https://github.com/kburson/aitm/issues/1405)

Independent research for #1401 and #1176 · P1 · S · Two-hour ceiling · Investigation 3 of 4

## Experiment

Check #158 and current read-only repository policy. Compare head-only merge, conditional ref update and any available queue or native mechanism against a stable control, a moved base, a changed head and a stop after authorization. Separate provider guarantees from modeled outcomes. Find the smallest enforceable path or record the missing guarantee.

## Evidence and stopping rule

- [x] Pin revisions, inputs, expected outcomes and negative controls. Save reproducible results and limits.
- [x] Report supported, refuted or inconclusive. Identify the smallest reliable next decision and a no-change option. Stop at the timebox or when the question is answered.

Read-only observations, offline disposable probes and synthetic inputs only. No product changes, new hosted resources, credential changes, operational writes, release or cutover. No expansion of the manual delivery exception. Replan after all four investigations.

Delivery status · Done · [Research signoff and Agent Cost](https://github.com/kburson/aitm/blob/7896c2a739fbbd08bf5427d1ea30be2ee1216bd0/.aitm/stories/014/1405/retro/close.md). Administrative research only. No product delivery credit.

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

