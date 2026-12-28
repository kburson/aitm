---
{
  "blocked-by": [],
  "blocking": [
    645
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/pickup.md",
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 646,
  "issue": "https://github.com/kburson/aitm/issues/646",
  "kind": "story",
  "origin": ".aitm/stories/006/646/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C01] Inventory external calls and integration witnesses",
  "trips": []
}
---

# [External adapters C01] Inventory external calls and integration witnesses

[Issue](https://github.com/kburson/aitm/issues/646)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/646)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · None

## Scope

Record caller, operation, runtime and transport, affected node IDs, proof owner, reviewed runner-only mechanisms and fixture-only limits. Resolve each entry against then-current trunk and forecast unchanged floor and ratio feasibility for the proposed classifications.

Primary locations: tools/ci/category_sweep_catalog.tsv, tools/ci/core_integration_durations.json, #631 inventories.

## Acceptance

- [ ] Reconcile checked-in manifests, actual pytest collection and standalone TIA. Verify no row lacks a disposition or story owner.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Pickup plan and exact trunk baseline](plan/pickup.md).

Linked PR [#700](https://github.com/kburson/aitm/pull/700) targets trunk. The collection baseline advanced to `fc956f6194acba5db88828796286235606cdc582` when #698 added seven Usage unit cases. Fresh collection and the inventory use that exact baseline.

[Independent exact-candidate source review](plan/source-review.md) accepted the revised inventory. Hosted CI passed. Trusted-verifier verification is tracked separately.

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-02T15:15:04Z` and the exact landed tree.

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

