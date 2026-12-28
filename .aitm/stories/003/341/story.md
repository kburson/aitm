---
{
  "blocked-by": [
    340
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "retro/2026-11-16-delivery.md"
  ],
  "id": 341,
  "issue": "https://github.com/kburson/aitm/issues/341",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-pr-feedback-replacement.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Run the short check on every push and the full suite once",
  "trips": []
}
---

# [#133] Run the short check on every push and the full suite once

[Issue](https://github.com/kburson/aitm/issues/341)

[GitHub issue #341](https://github.com/kburson/aitm/issues/341) · [Parent #133](../../001/133/story.md) · [Replacement](../../001/133/plan/2026-11-16-133-pr-feedback-replacement.md)

Rank 190. 4 implementation agent-hours, M, P1. Requires [#340](../340/story.md).

Run the short mapped check on every push. Run the full suite once for the head under review. Run it again only when a later push changes the mapped selection or falls back to the full suite. Cancel a run whose head has been superseded.

#337 measured final successful full attempts at about 6 to 9 minutes. The median wait from first registration to the final signed result was 22m 01s because those pull requests took 2 to 5 attempts. This story removes the repeated full runs. A full suite of up to 20 minutes is acceptable for the one reviewed head and for trunk.

## Done when

- An amended pull request does not start a second full suite unless the amendment changes the mapped selection or requires fallback.
- A superseded run is cancelled.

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

