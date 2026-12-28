---
{
  "blocked-by": [
    655
  ],
  "blocking": [
    694
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 825,
  "issue": "https://github.com/kburson/aitm/issues/825",
  "kind": "story",
  "origin": ".aitm/stories/008/825/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G08 budget follow-up] Seed exact dashboard Git objects without setup launches",
  "trips": []
}
---

# [External adapters G08 budget follow-up] Seed exact dashboard Git objects without setup launches

[Issue](https://github.com/kburson/aitm/issues/825)

Part of #642 and required for #694. Depends on #655. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use canonical local loose Git objects to seed the existing native dashboard witness. Preserve selected-runtime identity, exact nested regular bytes and mode, symbolic file refusal, and real checkout discovery. Account for all native starts and retire only redundant fixture Git initialization, add and commit calls.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:03:11Z` and the exact landed tree.

<details><summary>State history</summary>

```json
[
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

