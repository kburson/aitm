---
{
  "blocked-by": [
    691
  ],
  "blocking": [
    695,
    871
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 839,
  "issue": "https://github.com/kburson/aitm/issues/839",
  "kind": "story",
  "origin": ".aitm/stories/008/839/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters D01 incident SQLite follow-up] Select an SQLite transaction adapter for CI incidents",
  "trips": []
}
---

# [External adapters D01 incident SQLite follow-up] Select an SQLite transaction adapter for CI incidents

[Issue](https://github.com/kburson/aitm/issues/839)

Part of #642 and required for #695. Depends on #691. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Move the CI incident database open, BEGIN IMMEDIATE, FULL synchronous commit, rollback and close through an explicitly selected SQLite transaction adapter. Preserve timeout, persistence and native busy/rollback semantics without altering decision handling. Add or reuse one minimal native transaction witness and deterministic policy coverage. Leave the remaining incident policy test migration and raw replay file in their own slices.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:04:29Z` and the exact landed tree.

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

