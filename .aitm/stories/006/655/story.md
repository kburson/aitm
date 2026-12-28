---
{
  "blocked-by": [
    645
  ],
  "blocking": [
    694,
    825
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 655,
  "issue": "https://github.com/kburson/aitm/issues/655",
  "kind": "story",
  "origin": ".aitm/stories/006/655/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G08] Route dashboard and board planning reads through Git adapters",
  "trips": []
}
---

# [External adapters G08] Route dashboard and board planning reads through Git adapters

[Issue](https://github.com/kburson/aitm/issues/655)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/655)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Git CLI
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Use typed pinned tree/blob and checkout discovery operations. Keep board projection, timing and report policy outside the adapters.

Primary locations: tools/story_dashboard/evidence.py, tools/story_dashboard/snapshot.py, tools/board_sync/blocked_by.py.

## Acceptance

- [ ] Assert exact path and mode outcomes, read-only execution, and deterministic dashboard/board behavior against fakes.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:26:25Z` and the exact landed tree.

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

