---
{
  "blocked-by": [],
  "blocking": [
    3
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-11-27-hosted-ci.md",
    "plan/2026-11-27-pr-528-grok-sar.md",
    "retro/2026-11-27-delivery.md"
  ],
  "id": 527,
  "issue": "https://github.com/kburson/aitm/issues/527",
  "kind": "story",
  "origin": ".aitm/stories/005/527/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Add hosted Core PR validation prerequisite",
  "trips": []
}
---

# [Core] Add hosted Core PR validation prerequisite

[Issue](https://github.com/kburson/aitm/issues/527)

The owner authorized a separately delivered Core CI workflow for #470. See the [bounded delivery plan](plan/2026-11-27-hosted-ci.md) and [draft PR #528](https://github.com/kburson/aitm/pull/528).

[PR #528](https://github.com/kburson/aitm/pull/528) passed hosted repository CI and [Grok 4.7 source SAR](plan/2026-11-27-pr-528-grok-sar.md). Its merge `34fd11588a1fecf3d04f16a311f1be9bd2f33c3b` is on the #470 integration branch. Closure is held for the first passing Core job on refreshed draft [PR #526](https://github.com/kburson/aitm/pull/526).

## Done

[PR #528](https://github.com/kburson/aitm/pull/528) · [Verified delivery, sign-off and Agent Cost](retro/2026-11-27-delivery.md). GitHub issue closed at 2026-11-27T07:55:41Z. Project #24 read back Done.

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

