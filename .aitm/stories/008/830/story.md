---
{
  "blocked-by": [
    819
  ],
  "blocking": [
    695
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 830,
  "issue": "https://github.com/kburson/aitm/issues/830",
  "kind": "story",
  "origin": ".aitm/stories/008/830/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F04 warning sink ownership follow-up] Verify CI incident directory sink filesystem ownership",
  "trips": []
}
---

# [External adapters F04 warning sink ownership follow-up] Verify CI incident directory sink filesystem ownership

[Issue](https://github.com/kburson/aitm/issues/830)

Part of #642 and required for #695. Depends on #819. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Register exact calls owned by selected DirectorySink for private warning publication and acknowledgment. Preserve the native on-disk retry and public-directory refusal checks. Leave CLI replay reading and SQLite transaction migration in their separate adapter work.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:33:31Z` and the exact landed tree.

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

