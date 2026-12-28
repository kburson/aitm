---
{
  "blocked-by": [
    667,
    671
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
  "id": 678,
  "issue": "https://github.com/kburson/aitm/issues/678",
  "kind": "story",
  "origin": ".aitm/stories/006/678/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H12] Route relay dispatch and advisory jobs through hosted adapters",
  "trips": []
}
---

# [External adapters H12] Route relay dispatch and advisory jobs through hosted adapters

[Issue](https://github.com/kburson/aitm/issues/678)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/678)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub operational workflows
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H01, H05

## Scope

Swap AITM-owned dispatch and advisory shell API requests for supported entry points. Preserve event, target and credentials. Land the tested relay template or reusable entry point in its story PR to trunk. Then publish the existing planning relay operationally on planning, pinned to those landed bytes, and record exact target and authenticated readback.

Primary locations: tools/board_sync/planning-relay.yml, .github/workflows/scheduled-sweep-flag.yml, tools/ci/scheduled_sweep_flag.py.

## Acceptance

- [ ] Verify exact dispatch and ref in fixture, and exercise the existing scheduled readback without broadening permissions.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:47:56Z` and the exact landed tree.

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

