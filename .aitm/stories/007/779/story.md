---
{
  "blocked-by": [
    666,
    693
  ],
  "blocking": [
    695,
    813,
    832
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 779,
  "issue": "https://github.com/kburson/aitm/issues/779",
  "kind": "story",
  "origin": ".aitm/stories/007/779/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F09 follow-up] Route Usage backup bundle bytes through the filesystem adapter",
  "trips": []
}
---

# [External adapters F09 follow-up] Route Usage backup bundle bytes through the filesystem adapter

[Issue](https://github.com/kburson/aitm/issues/779)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/779)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #666, #693

## Scope

Move backup bundle readback, file copy, and exclusive file creation through the selected private filesystem adapter. Preserve descriptor custody, length/digest, modes, fsync and existing no-clobber publication. Cover operations with the existing native bundle checks and fake failure/policy tests. Limit this story to backup file custody and leave SQLite migration and other publication paths to their owning stories.

## Acceptance

- [ ] Retire the exact legacy calls in this scope and preserve existing caller and refusal behavior.
- [ ] Demonstrate the external operation through the production adapter, with named fake successors for any moved workflow assertions.
- [ ] Independently review the exact candidate and verify hosted CI and the landed trunk revision.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:57:57Z` and the exact landed tree.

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

