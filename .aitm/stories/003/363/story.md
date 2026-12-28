---
{
  "blocked-by": [],
  "blocking": [
    365
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-21-363-actions-evidence.json",
    "plan/2026-11-21-363-delivery-plan.md",
    "plan/2026-11-21-363-scheduled-run-contract.md",
    "retro/2026-11-21-363-sign-off.md"
  ],
  "id": 363,
  "issue": "https://github.com/kburson/aitm/issues/363",
  "kind": "spike",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 362,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Identify the run a failure flag should watch",
  "trips": []
}
---

# [Spike] Identify the run a failure flag should watch

[Issue](https://github.com/kburson/aitm/issues/363)

[GitHub issue #363](https://github.com/kburson/aitm/issues/363) · [Parent #362](../362/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 630. Priority P2. Size S.

Confirm that the flag watches the production scheduled Category full sweep from #361 in `kburson/aitm`, workflow ID `425235652`, path `.github/workflows/category-full-sweep.yml`, event `schedule`, branch `trunk`.

## Acceptance

- Read the canonical workflow metadata and exact attempt for [verified run 44864075824](https://github.com/kburson/aitm/actions/runs/44864075824/attempts/1). Record the authenticated identity, source, timestamps and successful same-attempt reconcile job.
- Define the activation floor and ordering key, what constitutes a qualifying failure or success, and the disposition of manual events, reruns, cancellations, incomplete runs, delayed or missing slots, and API errors. Specify the rule for a newer qualifying failure while the flag is active.
- Deliver the research receipt via a PR to `planning` with independent Grok PR review on the current candidate before merge. #365 consumes the accepted receipt.

[Delivery plan](plan/2026-11-21-363-delivery-plan.md).

[Research receipt](plan/2026-11-21-363-scheduled-run-contract.md) and [evidence](attachments/2026-11-21-363-actions-evidence.json).

[Delivery sign-off](retro/2026-11-21-363-sign-off.md).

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

