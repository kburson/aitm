---
{
  "blocked-by": [
    685,
    686,
    687
  ],
  "blocking": [
    695,
    696,
    757,
    812
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 689,
  "issue": "https://github.com/kburson/aitm/issues/689",
  "kind": "story",
  "origin": ".aitm/stories/006/689/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R11] Bind installed client callbacks to explicit qualification",
  "trips": []
}
---

# [External adapters R11] Bind installed client callbacks to explicit qualification

[Issue](https://github.com/kburson/aitm/issues/689)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/689)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · External CLI callbacks
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · R07, R08, R09

## Scope

Route live client launch and callback boundaries through selected typed production adapters. Keep parser and replay fixtures in normal CI.

Primary locations: packages/aitm-usage/src/aitm_usage/sources, packages/aitm-usage/src/aitm_usage/effort/adapters, packages/aitm-usage/src/aitm_usage/_isolated_qualification.py.

## Acceptance

- [ ] Execute changed supported client witnesses only on approved isolated hosts with cleanup. Record installed model/client evidence separately from supplied fixtures and report unavailable clients.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Live client checks require the approved client host and explicit credential isolation. Preserve fixture-only status where the supported live environment is unavailable.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T06:43:23Z` and the exact landed tree.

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

