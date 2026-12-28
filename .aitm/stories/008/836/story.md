---
{
  "blocked-by": [
    782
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
  "id": 836,
  "issue": "https://github.com/kburson/aitm/issues/836",
  "kind": "story",
  "origin": ".aitm/stories/008/836/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R02 process observer follow-up] Calibrate Linux accounting for the native configured hook",
  "trips": []
}
---

# [External adapters R02 process observer follow-up] Calibrate Linux accounting for the native configured hook

[Issue](https://github.com/kburson/aitm/issues/836)

Part of #642 and required for #694. Depends on #782. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Observe the existing native relative Git hook without changing the production hook or the witness contract. Preserve exact Git executable classification, validated non-Git child custody, full process ancestry and stage attribution, complete drain and current fail-closed behavior. Refuse unknown paths, directory state or executable identities. Keep calibration and an exact named receipt separate from the multi-host aggregate.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:54:27Z` and the exact landed tree.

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

