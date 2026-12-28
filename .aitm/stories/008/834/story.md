---
{
  "blocked-by": [
    652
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
  "id": 834,
  "issue": "https://github.com/kburson/aitm/issues/834",
  "kind": "story",
  "origin": ".aitm/stories/008/834/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G05 cached prefix follow-up] Avoid redundant Git probes beneath verified non-directory entries",
  "trips": []
}
---

# [External adapters G05 cached prefix follow-up] Avoid redundant Git probes beneath verified non-directory entries

[Issue](https://github.com/kburson/aitm/issues/834)

Part of #642 and required for #694. Depends on #652. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Allow the selected Usage pinned tree reader to reject a descendant of a verified cached non-tree entry without a new Git process. Preserve native pinned SHA, exact path bytes and file modes, cold traversal, missing inputs, deadline/byte limits and no working-copy changes. Verify symlink and regular file native evidence and deterministic cache/failure regressions.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:49:32Z` and the exact landed tree.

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

