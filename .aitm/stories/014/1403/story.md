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
  "id": 1403,
  "issue": "https://github.com/kburson/aitm/issues/1403",
  "kind": "spike",
  "origin": ".aitm/stories/014/1403/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Can retained graduation and authenticated board reads reconstruct exact pending work?",
  "trips": []
}
---

# [Spike] Can retained graduation and authenticated board reads reconstruct exact pending work?

[Issue](https://github.com/kburson/aitm/issues/1403)

Independent research for #1400 · P1 · S · Two-hour ceiling · Investigation 1 of 4

## Experiment

Replay the #1344 failure with a fresh process model. Compare retained operation evidence alone, adding a current board observation, and adding an operation-bound intent. Change one field, actor or operation at a time. Find the smallest durable input that separates a lost reply from no dispatch, stale ownership and success. Count resends and identify what Project 24 can actually expose.

## Evidence and stopping rule

- [x] Pin revisions, inputs, expected outcomes and negative controls. Save reproducible results and limits.
- [x] Report supported, refuted or inconclusive. Identify the smallest reliable next decision and a no-change option. Stop at the timebox or when the question is answered.

Read-only observations, offline disposable probes and synthetic inputs only. No product changes, new hosted resources, credential changes, operational writes, release or cutover. No expansion of the manual delivery exception. Replan after all four investigations.

Delivery status · Done · [Research signoff and Agent Cost](https://github.com/kburson/aitm/blob/7896c2a739fbbd08bf5427d1ea30be2ee1216bd0/.aitm/stories/014/1403/retro/close.md). Administrative research only. No product delivery credit.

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

