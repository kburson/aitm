---
{
  "blocked-by": [
    801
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
  "id": 827,
  "issue": "https://github.com/kburson/aitm/issues/827",
  "kind": "story",
  "origin": ".aitm/stories/008/827/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G07 budget follow-up] Combine TIA native Git root and object-format discovery",
  "trips": []
}
---

# [External adapters G07 budget follow-up] Combine TIA native Git root and object-format discovery

[Issue](https://github.com/kburson/aitm/issues/827)

Part of #642 and required for #694. Depends on #801. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Consolidate root and object-format discovery into one selected Git invocation while retaining the independent version handshake, pin validation, exact path bytes, unsupported-runtime refusal, empty and malformed output handling and the existing native TIA witness. Preserve root names with embedded or trailing newlines.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:18:04Z` and the exact landed tree.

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

